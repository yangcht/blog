"""Convert WordPress post HTML to Markdown for Hugo."""
from __future__ import annotations

import html as htmllib
import re

from bs4 import BeautifulSoup
from markdownify import MarkdownConverter

ALLBLOCKS = (
    r"(?:table|thead|tfoot|caption|col|colgroup|tbody|tr|td|th|div|dl|dd|dt|ul|ol|li|pre"
    r"|form|map|area|blockquote|address|math|style|p|h[1-6]|hr|fieldset|legend|section"
    r"|article|aside|hgroup|header|footer|nav|figure|figcaption|details|menu|summary)"
)
KNOWN_SHORTCODES = {"nggallery", "ngg", "caption"}
SITE_URL = re.compile(r"""(href|src)=(["'])https?://eagle\.lamost\.org/?""", re.I)


def autop(text: str) -> str:
    """Port of WordPress's wpautop(): blank lines → <p>, single newlines → <br />."""
    if not text.strip():
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    pres: list[str] = []

    def keep(m):
        pres.append(m.group(0))
        return f"<pre wp-pre-tag-{len(pres) - 1}></pre>"

    text = re.sub(r"<pre[^>]*>.*?</pre>", keep, text, flags=re.S | re.I)
    text += "\n"
    text = re.sub(r"<br\s*/?>\s*<br\s*/?>", "\n\n", text, flags=re.I)
    text = re.sub(r"(<" + ALLBLOCKS + r"[\s/>])", r"\n\n\1", text, flags=re.I)
    text = re.sub(r"(</" + ALLBLOCKS + r">)", r"\1\n\n", text, flags=re.I)
    text = re.sub(r"(<hr\s*?/?>)", r"\1\n\n", text, flags=re.I)
    text = re.sub(r"\n\n+", "\n\n", text)
    paras = re.split(r"\n\s*\n", text)
    text = "".join("<p>" + p.strip("\n") + "</p>\n" for p in paras if p.strip())
    text = re.sub(r"<p>\s*</p>", "", text)
    text = re.sub(r"<p>([^<]+)</(div|address|form)>", r"<p>\1</p></\2>", text)
    text = re.sub(r"<p>\s*(</?" + ALLBLOCKS + r"[^>]*>)\s*</p>", r"\1", text, flags=re.I)
    text = re.sub(r"<p>(<li.+?)</p>", r"\1", text)
    text = re.sub(r"<p><blockquote([^>]*)>", r"<blockquote\1><p>", text, flags=re.I)
    text = text.replace("</blockquote></p>", "</p></blockquote>")
    text = re.sub(r"<p>\s*(</?" + ALLBLOCKS + r"[^>]*>)", r"\1", text, flags=re.I)
    text = re.sub(r"(</?" + ALLBLOCKS + r"[^>]*>)\s*</p>", r"\1", text, flags=re.I)
    text = re.sub(r"(?<!<br />)\s*\n", "<br />\n", text)
    text = re.sub(r"(</?" + ALLBLOCKS + r"[^>]*>)\s*<br />", r"\1", text, flags=re.I)
    text = re.sub(r"<br />(\s*</?(?:p|li|div|dl|dd|dt|th|pre|td|ul|ol)[^>]*>)", r"\1", text, flags=re.I)
    text = re.sub(r"<br />\n$", "\n", text)
    for i, block in enumerate(pres):
        text = text.replace(f"<pre wp-pre-tag-{i}></pre>", block)
    return text.strip()


class _Converter(MarkdownConverter):
    """markdownify, but keep tables and embeds as raw HTML blocks."""

    def _raw(self, el, text, *args, **kwargs):
        raw = re.sub(r"\n\s*\n", "\n", str(el))
        return "\n\n" + raw + "\n\n"

    convert_table = _raw
    convert_iframe = _raw
    convert_object = _raw
    convert_embed = _raw
    convert_video = _raw
    convert_audio = _raw


MATH_ENV = r"\\begin\{(equation|align|eqnarray|gather|multline)(\*?)\}.*?\\end\{\1\2\}"
INLINE_MATH = r"(?<![\\$])\$(?![$\s])([^$\n]+?)(?<![\\\s])\$"


def has_math(html: str) -> bool:
    """True if the post uses LaTeX outside code blocks (so the page loads MathJax)."""
    text = re.sub(r"<pre.*?</pre>", "", html, flags=re.S | re.I)
    return bool(re.search(r"\$\$", text) or re.search(MATH_ENV, text, re.S) or re.search(INLINE_MATH, text))


def _clean_math(tex: str) -> str:
    """LaTeX as the author typed it: no <br>/<p> from the editor, entities decoded."""
    tex = re.sub(r"<br\s*/?>[ \t]*\n?", "\n", tex, flags=re.I)
    tex = re.sub(r"</?p[^>]*>", "\n", tex, flags=re.I)
    tex = htmllib.unescape(tex).replace("\r\n", "\n")
    return re.sub(r"\n{2,}", "\n", tex).strip()


def _shortcode_attr(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def to_markdown(html: str, albums: dict[str, str]) -> tuple[str, list[str]]:
    warnings: list[str] = []
    slots: dict[str, tuple[str, object]] = {}

    def slot(kind: str, value) -> str:
        key = f"XXSLOT{len(slots)}XX"
        slots[key] = (kind, value)
        return key

    def block(kind: str, value) -> str:
        return "\n\n" + slot(kind, value) + "\n\n"

    text = html.replace("\r\n", "\n").replace("\r", "\n")
    gutenberg = "<!-- wp:" in text
    text = re.sub(r"<!--\s*/?wp:.*?-->", "", text, flags=re.S)
    text = re.sub(r"<!--more.*?-->", lambda m: block("raw", "<!--more-->"), text, flags=re.S)

    def pre(m):
        attrs, body = m.group(1), m.group(2)
        lang = re.search(r"""lang=["']?([\w.+#-]+)""", attrs)
        lang = lang.group(1).lower() if lang else ""
        if not lang:
            body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)
            body = re.sub(r"</?(?:span|code|font|a|strong|em)\b[^>]*>", "", body, flags=re.I)
        return block("code", (lang, htmllib.unescape(body).strip("\n")))

    text = re.sub(r"<pre([^>]*)>(.*?)</pre>", pre, text, flags=re.S | re.I)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: block("math", _clean_math(m.group(1))), text, flags=re.S)
    text = re.sub(MATH_ENV, lambda m: block("math", _clean_math(m.group(0))), text, flags=re.S)
    text = re.sub(INLINE_MATH, lambda m: slot("imath", _clean_math(m.group(1))), text)
    text = SITE_URL.sub(r"\1=\2/", text)

    def caption(m):
        attrs, inner = m.group(1), m.group(2)
        img = re.search(r"""<img[^>]*\ssrc=["']([^"']+)""", inner)
        link = re.search(r"""<a[^>]*\shref=["']([^"']+)""", inner)
        words = re.sub(r"<[^>]+>", "", inner).strip()
        if not words:
            cap = re.search(r'caption="([^"]*)"', attrs)
            words = cap.group(1) if cap else ""
        if not img:
            warnings.append("caption without image")
            return words
        parts = [f'src="{_shortcode_attr(img.group(1))}"']
        if link:
            parts.append(f'link="{_shortcode_attr(link.group(1))}"')
        if words:
            parts.append(f'caption="{_shortcode_attr(htmllib.unescape(words))}"')
        return block("raw", "{{< figure " + " ".join(parts) + " >}}")

    text = re.sub(r"\[caption([^\]]*)\](.*?)\[/caption\]", caption, text, flags=re.S)

    def gallery(m):
        slug = albums.get(m.group(1))
        if not slug:
            warnings.append(f"unknown gallery id {m.group(1)}")
            return m.group(0)
        return block("raw", '{{< album "%s" >}}' % slug)

    text = re.sub(r"""\[nggallery\s+id=["']?(\d+)["']?[^\]]*\]""", gallery, text)
    text = re.sub(r"""\[ngg\s[^\]]*?ids=["']?(\d+)["']?[^\]]*\]""", gallery, text)
    for name in re.findall(r"\[([a-z][a-z0-9_-]*)(?=[\s\]])[^\]]*\]", text):
        if name not in KNOWN_SHORTCODES:
            warnings.append(f"unknown shortcode [{name}]")

    if not gutenberg:
        text = autop(text)
    text = re.sub(r"<br\s*/?>\s*\n", "<br />", text, flags=re.I)

    out = _Converter(heading_style="atx", bullets="*", escape_misc=False,
                     escape_underscores=False).convert(text)
    out = out.replace("  \n ", "  \n")
    out = re.sub(r"\n\n {1,3}(?=\S)", "\n\n", out)
    out = re.sub(r"[ \t]+\n(?!\S)", "\n", out)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()

    def restore(m):
        kind, value = slots[m.group(0)]
        if kind == "code":
            lang, code = value
            fence = "```"
            while fence in code:
                fence += "`"
            return f"{fence}{lang}\n{code}\n{fence}"
        if kind == "math":
            return f"$$\n{value}\n$$"
        if kind == "imath":
            return f"${value}$"
        return value

    return re.sub(r"XXSLOT\d+XX", restore, out), warnings


_ALLOWED = {"p", "br", "a", "em", "strong", "b", "i", "code", "pre", "blockquote"}
_DROP = {"script", "style", "img", "iframe", "object", "embed", "form", "input"}


def clean_comment(html: str) -> str:
    soup = BeautifulSoup(autop(html), "html.parser")
    for tag in soup.find_all(True):
        if tag.name in _DROP:
            tag.decompose()
    for tag in soup.find_all(True):
        if tag.name not in _ALLOWED:
            tag.unwrap()
            continue
        href = tag.get("href") if tag.name == "a" else None
        tag.attrs = {}
        if tag.name == "a":
            if href and re.match(r"https?://", href):
                tag["href"] = href
                tag["rel"] = "nofollow ugc"
            else:
                tag.unwrap()
    return str(soup).strip()

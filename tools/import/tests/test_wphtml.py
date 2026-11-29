from wphtml import autop, clean_comment, has_math, to_markdown

ALBUMS = {"2": "delingha", "24": "在东京-tokyo"}


def md(html):
    out, _warnings = to_markdown(html, ALBUMS)
    return out


def test_autop_paragraphs():
    assert autop("a\r\n\r\nb\nc") == "<p>a</p>\n<p>b<br />\nc</p>"


def test_autop_keeps_pre():
    out = autop("intro\n\n<pre lang=\"bash\">ls\n\nls -l\n</pre>\n\nend")
    assert '<pre lang="bash">ls\n\nls -l\n</pre>' in out
    assert "<p>intro</p>" in out and "<p>end</p>" in out
    assert "<br" not in out


def test_autop_does_not_wrap_block_tags():
    assert autop("<h2>T</h2>\n\ntext") == "<h2>T</h2>\n<p>text</p>"


def test_classic_post_becomes_paragraphs():
    assert md("first line\r\nsecond line\r\n\r\nnext para") == "first line  \nsecond line\n\nnext para"


def test_pre_lang_to_fence():
    assert md('<pre lang="python">if a < b: x = "&amp;"</pre>') == '```python\nif a < b: x = "&"\n```'


def test_code_block_untouched_by_math_and_shortcodes():
    html = "<pre>$$x$$ [nggallery id=2]\n\n<b>a[i]_b*c*</b></pre>"
    assert md(html) == "```\n$$x$$ [nggallery id=2]\n\n<b>a[i]_b*c*</b>\n```"


def test_pre_with_markup_inside_is_stripped_to_text():
    html = '<pre class="nb-stdout"><span class="x">a &lt; b</span><br />next</pre>'
    assert md(html) == "```\na < b\nnext\n```"


def test_math_preserved():
    html = "We know $$\\int_0^1 x\\,dx = \\frac{1}{2}$$ holds."
    assert md(html) == "We know\n\n$$\n\\int_0^1 x\\,dx = \\frac{1}{2}\n$$\n\nholds."


def test_math_environment_and_line_breaks():
    html = ("So,<br />\r\n\\begin{equation}\\label{eq:1}<br />\r\na_1 \\\\ b*c &lt; d<br />\r\n"
            "\\end{equation}<br />\r\nwhen $\\omega &lt; 1$, see Eq.(\\ref{eq:1}).")
    assert md(html) == (
        "So,\n\n$$\n\\begin{equation}\\label{eq:1}\na_1 \\\\ b*c < d\n\\end{equation}\n$$\n\n"
        "when $\\omega < 1$, see Eq.(\\ref{eq:1}).")


def test_inline_dollar_math_untouched_by_markdown():
    assert md("lines of H$_2$O and $\\tt{CLIC/GILDAS}$ ok") == "lines of H$_2$O and $\\tt{CLIC/GILDAS}$ ok"


def test_internal_links_rewritten():
    html = ('<a href="http://eagle.lamost.org/2012/05/x/">x</a> '
            '<img src="https://eagle.lamost.org/wp-content/uploads/2012/05/a.png" alt="a" /> '
            '<a href="http://eagle.lamost.org">home</a>')
    assert md(html) == "[x](/2012/05/x/) ![a](/wp-content/uploads/2012/05/a.png) [home](/)"


def test_gallery_shortcodes():
    assert md("[nggallery id=2]") == '{{< album "delingha" >}}'
    assert md('[ngg src="galleries" ids="24" display="basic_thumbnail"]') == '{{< album "在东京-tokyo" >}}'


def test_caption_shortcode():
    html = '[caption id="attachment_9" align="aligncenter" width="300"]<a href="/big.png"><img src="/a.png" alt="x" /></a> 图 Text[/caption]'
    assert md(html) == '{{< figure src="/a.png" link="/big.png" caption="图 Text" >}}'


def test_gutenberg_comments_removed():
    html = '<!-- wp:paragraph -->\n<p>Hello <span class="grammar" data-index="1">world</span></p>\n<!-- /wp:paragraph -->'
    assert md(html) == "Hello world"


def test_more_tag_kept():
    assert md("intro\n\n<!--more-->\n\nrest") == "intro\n\n<!--more-->\n\nrest"


def test_justify_style_dropped():
    assert md('<p style="text-align: justify;">Text</p>') == "Text"


def test_table_kept_as_html():
    out = md("before\n\n<table><tr><td>a</td></tr></table>\n\nafter")
    before, table, after = out.split("\n\n")
    assert (before, after) == ("before", "after")
    assert table.replace("\n", "") == "<table><tr><td>a</td></tr></table>"


def test_unknown_shortcode_warns():
    out, warnings = to_markdown("[wp_sitemap_page only=\"post\"]", ALBUMS)
    assert warnings == ['unknown shortcode [wp_sitemap_page]']


def test_clean_comment_strips_tags():
    html = 'Hi <script>alert(1)</script><img src=x onerror=y>\n\n<a href="http://x.org" onclick="z">link</a> <em>ok</em>'
    assert clean_comment(html) == '<p>Hi </p>\n<p><a href="http://x.org" rel="nofollow ugc">link</a> <em>ok</em></p>'


def test_has_math():
    assert has_math("a $$x$$ b")
    assert has_math("\\begin{equation}x\\end{equation}")
    assert has_math("water H$_2$O")
    assert not has_math("<pre>$x$</pre> plain text")
    assert not has_math("costs 5 dollars")

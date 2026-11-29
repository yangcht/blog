---
title: LyX beamer主题设置的笔记
date: '2011-01-01T14:30:41+08:00'
lastmod: '2015-04-27T17:51:16+08:00'
slug: lyx-beamer主题相关笔记
url: /2011/01/lyx-beamer主题相关笔记/
categories:
- Linux
- Note
- computer
tags:
- Latex
- Linux
- LyX
- Notes
- beamer
wp_id: 307
---

总是觉得Beamer的默认主题太单调了，于是要换一下。在网站上偶然碰到了[Beamer theme matrix](http://www.hartwork.org/beamer-theme-matrix/)这个网站，于是发现，原来有这么多主题可以变化……看来我还有很多要学……于是为了知道我电脑里安装的主题和颜色主题，我用下面命令查看已安装sty的文件。

```bash
ls /usr/share/texmf/tex/latex/beamer/themes/theme
ls /usr/share/texmf/tex/latex/beamer/themes/color
```

然后在LyX的“文档”菜单中设置文档的LaTeX序，加入

```latex
\usetheme{Luebeck}
% or AnnArbor, Antibes,Bergen, Berkeley, Berlin, Boadilla,
%CambridgeUS, Copenhagen, Darmstadt, default, Dresden,
%Frankfurt, Goettingen, Hannover, Ilmenau, JuanLesPins,
%Luebeck, Madrid, Malmoe, Marburg, Montpellier, PaloAlto,
%Pittsburgh, Rochester, Singapore, Szeged, Stockton,
%boxes, Warsaw...

\usecolortheme{beaver}
%albatross, orchid, beaver, rose, beetle, seagull, crane.
%seahorse, default, sidebartab, dolphin , structure
%dove, whale, fly, wolverine, lily
```

其中被注释掉的就是我电脑里现有的所有theme和color theme，方便我以后随时选择。  
如果这些主题都不能满足你的要求的话，你可以去google一下beamer的主题，然后把相应的.sty文件下载下来存到/usr/share/texmf/tex/latex/beamer/themes/对应的目录下面，然后texhash一下，再点击LyX的“工具”菜单栏里面的“重配置”，下次就可以使用了。

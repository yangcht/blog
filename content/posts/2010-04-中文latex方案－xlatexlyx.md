---
title: 中文LaTeX方案－XeLaTeX+LyX
date: '2010-04-24T21:20:47+08:00'
lastmod: '2021-08-19T16:03:28-04:00'
slug: 中文latex方案－xlatexlyx
url: /2010/04/中文latex方案－xlatexlyx/
categories:
- Linux
- Note
tags:
- Linux
- LyX
- Notes
- XeLaTeX
wp_id: 88
---

这两天一直在折腾linux下面的CJK包（本人用的是CentOS 5.4），不管尝试了多少种方法，结果都是以失败而告终。本来打算放弃的，后来一个师兄给我说，CTeX已经过时了，而XeLaTeX会成为主流。我就将信将疑的尝试是用XeLaTeX系统。

看了很多人写的关于XeLaTeX的文章，其中的一个最大的好处就是它可以使用系统自带的字体，而不需要自己去配置CJK包。所以免去了很多麻烦，相信这也会成为未来中文LaTeX的主流。

安装XeLaTeX一般是随着TeXLive包而安装，TeXLive从2008和2009都含有XeTeX和XeLaTeX。推荐的方式是网络安装。关于安装的办法可以看看:[CNBLOG](http://www.cnblogs.com/uwenida/archive/2010/02/01/1661354.html)，Red Hat环境下安装只需要把apt-get改成yum安装的模式即可。

安装好TeXLive2009（包含XeLaTeX）之后，你需要安装LyX。我推荐LyX的理由是因为他是一个“所见即所得的”（不是完全的）TeX排版系统，相当于一个XeLaTeX的前端。安装办法还是推荐用yum的方式。rpmforge的源里面有这个软件。

接下来我们配置字体，具体的可以参照[UBUNTUFORM](http://forum.ubuntu.org.cn/viewtopic.php?f=35&t=168940)。

之后就是配置LyX使之能够运用XeLaTeX编译。方法是在LyX的“文档”菜单栏里选择“首选项”，然后在“语言”栏里选择“中文”和 "utf-8 plain"的选项。然后在LaTeX序里加入

```latex
\usepackage{fontspec,xltxtra,xunicode}
\usepackage{zhfont}
\zhspacing
\setzhmainfont[BoldFont=LiHei Pro]{KaiTi_GB2312}
\setmainfont{TeX Gyre Pagella}
\setmonofont{Monaco}
\setsansfont{Trebuchet MS}
```

然后选择“应用”，最好把你的这个保存为一个模板，以后就可以用来写中文的文档。另外，如果你想得到一个比较好的数学公式字体的话，只需要简单的修改“文档”中“字体”下的“罗马字体”即可。

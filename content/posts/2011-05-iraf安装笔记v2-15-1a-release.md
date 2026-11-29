---
title: IRAF安装笔记 (V2.15.1a Release)
date: '2011-05-17T22:36:25+08:00'
lastmod: '2015-04-27T17:42:05+08:00'
slug: iraf安装笔记v2-15-1a-release
url: /2011/05/iraf安装笔记v2-15-1a-release/
categories:
- Astronomy
- Linux
- Note
tags:
- Astronomy
- Iraf
- Linux
- Notes
wp_id: 37740
---

今天刚从兴隆观测实习归来，这次在山上碰到同学在处理超新星的光谱数据（2.16m的[BFOSC](http://www.xinglong-naoc.org/picture/BFOSC_resize.jpg)观测结果），他用的是IRAF（关于IRAF的介绍可以参看：[IRAF安装之傻瓜篇](http://clearskies.lamost.org/archives/24) 中前几段内容），之前身边的同学做本科论文的时候有人用过IRAF，早已久仰大名，但是因为自己不需要使用，所以也没有安装过。之前，我接触到的都是单天线的毫米波和亚毫米波段的数据，用的都是[GILDAS](http://www.iram.fr/IRAMFR/GILDAS/)和[SURF](http://docs.jach.hawaii.edu/star/sun216.htx/sun216.html)等软件，其实对IRAF还很陌生。于是今天回到机房就立即实践安装了一下。

安装之前，我google了一下安装方法，发现结果大多是2006年的，而现在新出的IRAF必然有一些新的或许更加简单的安装方法，于是我去IRAF官网看了看。发现新版本安装比较简单，下面我做个简单描述（我使用的操作系统是32位Linux，该方法可能不适用于Mac OSX）：  
首先要建立一个文件夹/iraf/iraf用来放置IRAF程序，具体做法是在终端里输入

```bash
su
```

然后输入密码，进入超级用户模式（从这时开始要谨慎操作，注意避免误删文件），然后建立文件夹

```bash
cd /
mkdir -p /iraf/iraf
```

然后从[IRAF的ftp](ftp://iraf.noao.edu/iraf/v215/PCIX/iraf-linux.tar.gz)上下载V2.15版本的IRAF，通过下面命令放到/iraf/iraf目录下，并解压缩

```bash
wget ftp://iraf.noao.edu/iraf/v215/PCIX/iraf-linux.tar.gz
mv ./iraf-linux.tar.gz /iraf/iraf
cd /iraf/iraf
tar -xvf  ./iraf-linux.tar.gz
```

然后你需要创建iraf用户（注意要给iraf-linux.tar.gz权限），你可以通过图形化的工具(不管什么版本的桌面Linux，都应该有对应的系统管理项)，也可以通过命令行输入**useradd**的方法，iraf用户的目录是/iraf/iraf/local，iraf使用的shell是csh或者tcsh，具体命令是

```bash
useradd -s /bin/csh -d /iraf/iraf/local iraf
passwd iraf (回车之后，不要把密码也设置成iraf，密码越复杂越好，笔者曾经因为这个密码遭到过黑客攻击)
sudo chown -R iraf /iraf
```

然后开始安装：设置环境变量

```bash
su - iraf
setenv iraf /iraf/iraf
exit
```

然后退出csh，在root下运行安装脚本

```bash
su
csh /iraf/iraf/unix/hlib/install
```

然后按照提示安装（基本上是一路回车）。这样基本上IRAF就安装好了。打开终端，输入

```bash
su - iraf
cl
```

出现

```
NOAO/IRAF PC-IRAF Revision 2.15.1a EXPORT Mon Feb 21 18:54:16 MST 2011
This is the EXPORT version of IRAF V2.15.1a supporting PC systems.

Welcome to IRAF.  To list the available commands, type ? or ??.  To get
detailed information about a command, type `help <command>'.  To run  a
command  or  load  a  package,  type  its name.   Type  `bye' to exit a
package, or `logout' to get out  of the CL.    Type `news' to find  out
what is new in the version of the system you are using.

Visit http://iraf.net if you have questions or to report problems.

The following commands or packages are currently defined:

dataio.     images.     lists.      obsolete.   proto.      system.
dbms.       language.   noao.       plot.       softools.   utilities.

ecl>
```

就说明IRAF就运行起来了。安装基本告一个段落。

如果你同样使用上面方法安装遇到了问题，也欢迎留言交流～

```
exit
```

---
title: 图腾 (totem) 丢失 gstreamer audioconvert 和 viedoscale 问题的解决
date: '2011-02-22T15:03:17+08:00'
lastmod: '2015-04-27T17:53:04+08:00'
slug: totem-“丢失”-gstreamer-audioconvert-和-viedoscale-问题的解决
url: /2011/02/totem-“丢失”-gstreamer-audioconvert-和-viedoscale-问题的解决/
categories:
- Linux
- Note
- computer
tags:
- Linux
- Notes
- Totem
wp_id: 381
---

问题：用totem播放视频文件时，会出现提示丢失gstreamer插件：element-audioconvert 和 element-videoscale，然而实际上电脑上已经安装过gstreamer的base element。这点导致nautilus中视频的thumbnail都无法显示。  
（如果是命令行，则有如下错误提示：

```bash
** Message: Missing plugin: gstreamer|0.10|totem|GStreamer 组件 audioconvert|element-audioconvert (GStreamer 组件 audioconvert)
** Message: Missing plugin: gstreamer|0.10|totem|GStreamer 组件 videoscale|element-videoscale (GStreamer 组件 videoscale)
** Message: PackageKit: xid = 167772164
** Message: PackageKit: Codec nice name: GStreamer 组件 audioconvert
** Message: PackageKit: structure: gstreamer0.10(element-audioconvert)
** Message: PackageKit: Codec nice name: GStreamer 组件 videoscale
** Message: PackageKit: structure: gstreamer0.10(element-videoscale)
** Message: PackageKit: Did not install codec: did not agree to search）
```

但之后，如果忽略此错误，视频仍然可以正常播放。

解决办法：  
删除 ~/.gstreamer-x.x/registry\*.\*

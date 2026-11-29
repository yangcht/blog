---
title: Obfuscated ssh Client under Linux
date: '2013-03-10T12:21:20+08:00'
lastmod: '2017-06-27T09:42:51+08:00'
slug: obfuscated-ssh-client-under-linux
url: /2013/03/obfuscated-ssh-client-under-linux/
categories:
- Astronomy
- Internet
- Linux
- Note
- computer
tags:
- Astronomy
- Linux
- Notes
- computer
- ssh
wp_id: 39098
---

SSH is a powerful tool not only for astronomers. We often use it to download observation data from the observatory's server or run some complicated programs on remote (overseas) servers. ***But for the reason as we all know***, the SSH tunnels are always being obstructed. So we need some technique to get over such obstruction. Therefore, the obfuscated SSH turns out to be a sufficient method.

I will describe how to use obfuscated SSH_TUNNEL under Linux as below:  
(Original Code: [Here](https://github.com/brl/obfuscated-openssh "github_code"))

INSTALLATION:

```bash
wget http://aenes.googlecode.com/files/brl-obfuscated-openssh.zip
unzip brl-obfuscated-openssh.zip
cd ./brl-obfuscated*
./configure  --prefix=/usr/local/newssh --sysconfdir=/etc/newssh
make
make install
```

Then you need to configure the ssh server following the guide [here](http://xijie.wordpress.com/2012/06/06/%E5%AE%89%E8%A3%85obfuscated%E5%8F%8D%E5%88%B6gfw%E5%AF%B9ssh%E8%BF%9E%E6%8E%A5%E7%9A%84%E5%B9%B2%E6%89%B0/ "ssh server").

USAGE:  
Then use this to run the ssh client:

```bash
/usr/local/newssh/bin/ssh -N -v -Z ObfuscateKeyWord -p ***** username@hostname -D 127.0.0.1:7070
```

There are 4 parameters you need to specify: "ObfuscateKeyWord" is the obfuscated keyword you set in the configuration file (sshd_config) of the server, "\*\*\*\*\*" is the ssh server port number, "username" and "hostname" are as the name described.

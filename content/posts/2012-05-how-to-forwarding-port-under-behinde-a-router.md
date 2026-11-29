---
title: Forwarding port behide a router
date: '2012-05-02T14:33:43+08:00'
lastmod: '2017-06-28T12:51:05+08:00'
slug: how-to-forwarding-port-under-behinde-a-router
url: /2012/05/how-to-forwarding-port-under-behinde-a-router/
categories:
- Astronomy
- Linux
- Note
tags:
- Internet
- Linux
- Notes
- ssh
wp_id: 38663
---

Yesterday I was trying to configure my computer behind a router to enable it for the SSH connection from outside the router. After some google-ing, I found many ways all involving changing the iptables rules, but all turned out to be failures. Finally, under the help of Daizhong, I found the working way to configure my computer in order to solve the problem.

Before beginning all the operation below, you need to setup the router to fix your IP address and set the forwarding port through the ADMIN page (normally is 192.168.1.1) of your router(two steps, first is fixing your IP address and then set the port forwarding).

The following steps are:  
Firstly, you need to edit the SSHD configuration file

```bash
vi /etc/ssh/sshd_config
```

to enable the port forwarding you set on the ADMIN page of your router.  
Then, you need to edit file

```bash
vi /etc/services
```

to set the value of ssh port to the number you gave before.  
After that, you should set the firewall either using terminal or UI tools to allow the port for ssh. The terminal way is by adding the following line into the file /etc/sys config/iptables:

```bash
-A RH-Firewall-1-INPUT -m state --state NEW -m tcp -p tcp --dport XXXX -j ACCEPT
```

put your port number to the position of "XXXX".  
In the end, you should set the port allowed under SELinux using:

```bash
 sudo semanage port -a -t ssh_port_t -p tcp XXXX
```

In the end, you can restart the sshd and iptables for a test, by using:

```bash
service sshd restart
service iptables restart
ssh username@ip -p XXXX
```

.

Note all the commands above need superuser account.

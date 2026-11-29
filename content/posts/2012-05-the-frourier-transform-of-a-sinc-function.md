---
title: Fourier Transform of a Sinc function
date: '2012-05-07T20:52:15+08:00'
lastmod: '2021-08-19T16:00:06-04:00'
slug: the-frourier-transform-of-a-sinc-function
url: /2012/05/the-frourier-transform-of-a-sinc-function/
categories:
- Astronomy
- Math
- Note
tags:
- Astronomy
- Fourier Transform
- Math
- Notes
wp_id: 38679
math: true
---

A few days ago, I was trying to do the convolution between a Sinc function and a Gaussian function. But I got stuck from the first step, when I tried to solve that by using the **convolution theorem**, namely the Fourier transform of the Sinc(x), although I knew it is very easy to find the right answer by Googling or Mathematica. But it is worth a try to be done by hand. So, here we go:

We know that the Fourier transform of Sinc(z) is,

$$
\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-i \omega z} dz
$$

and

$$
\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-i \omega z} dz = \int_{-\infty}^{+\infty} {{e^{iz}-e^{-iz}}\over{2iz}} e^{-i \omega z} dz.
$$

So,

$$
\begin{equation}\label{eq:1}
\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-i \omega z} dz={1 \over {2i}} \int_{-\infty}^{+\infty} {{e^{i(1-\omega)z}}\over{z}} dz + {1 \over {2i}} \int_{+\infty}^{-\infty} {{e^{-i(1+\omega)z}}\over{z}} dz.
\end{equation}
$$

Let us consider the first item, when $\omega < 1$, namely $(1-\omega)>0$, we can choose the path below to do the contour integration.

[![](/wp-content/uploads/2012/05/10daxwp.png "10daxwp")](/wp-content/uploads/2012/05/10daxwp.png)

Using the method of complex residues, we take the contour with no singular point, separating the path into four parts, namely A, B, C and D shown as the red letters in the figure. Thus,

$$
\begin{equation}\label{eq:2}
\begin{split}
\oint {{e^{i(1-\omega)z}}\over{z}} dz=\lim_{\substack{{\rho \to 0}\\{R\to\infty}}} \int_{-R}^{-\rho}{{e^{i(1-\omega)z}}\over{z}} dz+ \lim_{\rho \to 0} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz +\lim_{\substack{{\rho \to 0}\\{R\to\infty}}} \int^{R}_{\rho}{{e^{i(1-\omega)z}}\over{z}} dz\\
+\lim_{R \to \infty} \int_{D}{{e^{i(1-\omega)z}}\over{z}} dz = 2\pi i {\mathrm{Res}} f(z)=0.
\end{split}
\end{equation}
$$

Also if $ (1-\omega)>0$, namely $~\omega < 1$, and when $~{R \to \infty}$ and $~{\rho \to 0}$, it is easy to prove using [Jordan's lemma](http://mathworld.wolfram.com/JordansLemma.html), that the fourth term is equal to zero. Thus we can the rewrite the rest items as,

$$
\int_{-\infty}^{0_{-}}{{e^{i(1-\omega)z}}\over{z}} dz+\int^{+\infty}_{0_{+}}{{e^{i(1-\omega)z}}\over{z}} dz =\int_{-\infty}^{+\infty}{{e^{i(1-\omega)z}}\over{z}} dz =-\lim_{\rho \to 0} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz.
$$

In order to calculate the value of the item on the right side, I use $z=\rho e^{i\theta}$, so $dz=i \rho e^{i\theta}d\theta$, then we have,

$$
\lim_{\rho \to 0} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz=\lim_{\rho \to 0}\int_{\pi}^0 \exp[i (1-\omega) \rho e^{i \theta}] i d\theta=\int_{\pi}^0id\theta=i(0-\pi)=-i \pi.
$$

So, in the end, we get the value of the first integration item shown in the Eq.(\ref{eq:1}),

$$
\begin{equation}\label{eq:3}
\int_{-\infty}^{+\infty}{{e^{i(1-\omega)z}}\over{z}} dz = i\pi,\quad \omega<1.
\end{equation}
$$

When $\omega>1$, according to Jordan's lemma, we can not get the fourth item in the Eq.(\ref{eq:2}) to be zero. So we have to choose another path for finalizing the integration.  
So I chose the path below to deal with such a situation,

[![](/wp-content/uploads/2012/05/10wp.png "10wp")](/wp-content/uploads/2012/05/10wp.png)

It is not hard to calculate the same way as the previous one,

$$
\begin{equation}\label{eq:4}
\begin{split}
\oint {{e^{i(1-\omega)z}}\over{z}} dz=\lim_{\substack{{\rho \to 0}\\{R\to\infty}}} \int_{R}^{\rho}{{e^{i(1-\omega)z}}\over{z}} dz+ \lim_{\rho \to 0} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz +\lim_{\substack{{\rho \to 0}\\{R\to\infty}}} \int^{-R}_{-\rho}{{e^{i(1-\omega)z}}\over{z}} dz\\
+\lim_{R \to \infty}\int_{D}{{e^{i(1-\omega)z}}\over{z}} dz = 2\pi i {\mathrm{Res}} f(z)=0,
\end{split}
\end{equation}
$$

and here again I use the same trick, $z=R e^{i\theta}$, so $dz=i R e^{i\theta}d\theta$. Because $\omega>1$,

$$
\lim_{R \to \infty} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz=\lim_{R \to \infty}\int_{\pi}^0 \exp[i (1-\omega) R e^{i \theta}] i d\theta=\int_{\pi}^0 0 \times id\theta=0,
$$

$$
\lim_{\rho \to 0} \int_{B}{{e^{i(1-\omega)z}}\over{z}} dz=\lim_{\rho \to 0}\int^{\pi}_0 \exp[i (1-\omega) \rho e^{i \theta}] i d\theta=\int^{\pi}_0 i d\theta=i(\pi-0)=i \pi.
$$

So, in the end,

$$
\begin{equation}\label{eq:5}
\int_{-\infty}^{+\infty}{{e^{i(1-\omega)z}}\over{z}} dz = i\pi,\quad \omega>1.
\end{equation}
$$

Now, let's move on to the second part in the Eq.(\ref{eq:1}). Following the same steps, using contour above real axis I get,

$$
\begin{equation}\label{eq:6}
\int_{+\infty}^{-\infty}{{e^{-i(1+\omega)z}}\over{z}} dz = \lim_{\rho \to 0}\int_{\pi}^0 \exp[-i (1+\omega) \rho e^{i \theta}] i d\theta = -i\pi,\quad \omega< -1; \end{equation}
$$

and using contour blow real axis I get,

$$
\begin{equation}\label{eq:7} \int_{+\infty}^{-\infty}{{e^{-i(1+\omega)z}}\over{z}} dz = \lim_{\rho \to 0}\int^{\pi}_0 \exp[-i(1+\omega) \rho e^{i \theta}] i d\theta = i\pi,\quad \omega>-1.
\end{equation}
$$

Finally, we can write the answer as, if $-1< \omega<1$

$$
\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-i \omega z} dz={1 \over {2i}} \int_{-\infty}^{+\infty} {{e^{i(1-\omega)z}}\over{z}} dz + {1 \over {2i}} \int_{+\infty}^{-\infty} {{e^{-i(1+\omega)z}}\over{z}} dz={{\pi}\over2}+{{\pi}\over2}=\pi;
$$

and if $\omega>1$ and $\omega<-1$

$$
\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-i \omega z} dz={1 \over {2i}} \int_{-\infty}^{+\infty} {{e^{i(1-\omega)z}}\over{z}} dz + {1 \over {2i}} \int_{+\infty}^{-\infty} {{e^{-i(1+\omega)z}}\over{z}} dz={{\pi}\over2}-{{\pi}\over2}=0.
$$

(Note: if we define the Fourier Transform as $\int_{-\infty}^{+\infty} {{\sin(z)}\over{z}} e^{-2\pi i \omega z} dz,$ Then the result could be a little different.)

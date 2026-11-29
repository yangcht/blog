---
title: Some notes on dust emission, dust mass, etc
date: '2011-09-01T16:02:18+08:00'
lastmod: '2017-06-28T13:00:18+08:00'
slug: a-note-on-some-calculation-related-to-dust-emission
url: /2011/09/a-note-on-some-calculation-related-to-dust-emission/
categories:
- Astronomy
- Note
tags:
- Astronomy
- ISM
- Notes
- Radiative transfer
- Submm
- dust
- radiation
wp_id: 37798
math: true
---

We start from the basic formula from the theory of radiative transfer, namely the formal solution of the radiative transfer equation,

$$
\begin{equation}
{dI_\nu \over d\tau_\nu} = -I_\nu+S_\nu .
\end{equation}
$$

We can derive the formal solution of the equation as

$$
\begin{equation} \label{eq:2}
I_\nu (\tau_\nu)=I_\nu(0)e^{-\tau_\nu}+\int^{\tau_\nu}_0 e^{-(\tau_\nu-\tau_\nu ')}S_\nu(\tau_\nu ')d\tau_\nu '.
\end{equation}
$$

If we now consider a CONSTANT SOURCE FUNCTION $S_\nu$, then Eq.(\ref{eq:2}) gives the solution

$$
\begin{equation}\label{eq:3}
I_\nu(\tau_\nu)=I_\nu(0)e^{-\tau_\nu}+S_\nu(1-e^{-\tau_\nu}).
\end{equation}
$$

Here we use [Kirchhoff's Law in thermal radiation](http://en.wikipedia.org/wiki/Kirchhoff's_law_of_thermal_radiation "wiki") for further discussions, regarding the dust as a blackbody. So we can rewrite the Eq.(\ref{eq:3}) as

$$
\begin{equation}\label{eq:4}
I_\nu(\tau_\nu)=I_\nu(0)e^{-\tau_\nu}+B_\nu(1-e^{-\tau_\nu}),
\end{equation}
$$

and $B_\nu$ is the Planck Function. Because we do not consider the emission behind the medium which is not from the dust, we simply let $I_\nu(0)=0$. Finally we can reform the formula as below,

$$
\begin{equation}\label{eq:5}
I_\nu(\tau_\nu)=B_\nu(1-e^{-\tau_\nu}),
\end{equation}
$$

Then we can define the opacity

$$
\begin{equation}\label{eq:6}
\tau_\nu=\int^s_0 \kappa_\nu \rho ds,
\end{equation}
$$

and we will get

$$
\begin{equation}\label{eq:7}
I_\nu(\tau_\nu)=B_\nu(1-e^{\int^0_s \kappa_\nu \rho ds}).
\end{equation}
$$

In Rayleigh-Jeans Regime, $\tau_\nu \ll 1$, so

$$
\begin{equation}\label{eq:8}
I_\nu(\tau_\nu) \approx B_\nu \tau_\nu = B_\nu \int^s_0 \kappa_\nu \rho ds.
\end{equation}
$$

In practically observational view, the relation between monochromatic specific intensity $I_\nu$ and a Plank Function at $T_d$ is defined using emissivity $\epsilon_\nu$ or $Q_\nu$, namely $I_\nu=Q_\nu B_\nu (T_d)$. In the same way, we consider the Rayleigh-Jeans Regime, the opacity will be $\tau_\nu \approx Q_\nu$. Then we often use an exponential function to fit the data as

$$
\begin{equation}\label{eq:9}
I_\nu(\tau_\nu) = \tau_0 (\nu / \nu_0)^\beta B_\nu.
\end{equation}
$$

And $\tau_0=1$, $\nu_0$ is the frequency where $\tau_0=1$. $\beta$ is the so-called emissivity index, which is about 1.5~2, see L. Dunne et al., 2001 (1). For big dust grains, it tends to be 2 while for smaller ones, the value becomes lower.  
If we assume $\kappa_\nu$ is a constant along the path, then we can reform Eq.(\ref{eq:8}) as

$$
\begin{equation}\label{eq:10}
I_\nu(\tau_\nu) = B_\nu \kappa_\nu \rho s = B_\nu \kappa_\nu \rho V {S \over V}={B_\nu \kappa_\nu M_d \over N \sigma},
\end{equation}
$$

where $V$ is the total volume of the cloud, $M_d$ is the total dust mass, $N$ is the total number of dust grains, and $\sigma$ is the cross section of one dust grain.  
Because $S_\nu=I_\nu \Omega_s$, $\Omega_s=N\sigma/D^2$, and $L_\nu=4 \pi D^2 S_\nu$ so

$$
\begin{equation}\label{eq:11}
S_\nu=B_\nu \kappa_\nu M_d {\Omega_s \over N \sigma}=B_\nu \kappa_\nu M_d {N \sigma \over D^2 N \sigma} = {B_\nu \kappa_\nu M_d \over D^2}
\end{equation}
$$

and

$$
\begin{equation}\label{eq:12}
L_\nu=4 \pi D^2 S_\nu = 4 \pi B_\nu \kappa_\nu M_d.
\end{equation}
$$

When the redshift is non-negligible, we need to use luminosity distance $D_L$ to replace the distance $D$ used above. Thus the flux and luminosity should be corrected (called K-correction). Because the energy of the source is constant. So we use

$$
\begin{equation}\label{eq:12.1}
L_{\nu_e} {\nu_e} =L_{\nu_o} {\nu_o},\quad 1+z={\nu_e} / {\nu_o} \Rightarrow L_{\nu_o}=(1+z)L_{\nu_e},
\end{equation}
$$

and

$$
\begin{equation}\label{eq:12.2}
\quad D_L=\sqrt{L_{\nu_o}/4\pi},
\end{equation}
$$

to correct the formula above, where ***e*** stands for the rest frame quantity and ***o*** stands for the observed quantity. Then we reform the formula Eq. (\ref{eq:11}) and Eq. (\ref{eq:12}) as below,

$$
\begin{equation}\label{eq:12.3}
S_\nu={(1+z) \over {D_L}^2} B_\nu \kappa_\nu M_d, \quad L_\nu=4 \pi B_\nu \kappa_\nu M_d.
\end{equation}
$$

The left one above is the formula (1) in Beelen et al., 2006 (3). IF we want to get the far-infrared (FIR hereafter) luminosity, we should simply integrate over the FIR (cover the whole dust continuum) as,

$$
\begin{equation}\label{eq:12.4}
L_{FIR}=4 \pi M_{dust} \int{\kappa_\nu B_\nu(T_d) d\nu} .
\end{equation}
$$

Then, we can define $L_\nu= (L f_\nu) / ( \int f_\nu' d\nu ')$, and then

$$
\begin{equation}\label{eq:13}
{L f_\nu \over \int f_\nu' d\nu '}= B_\nu \kappa_\nu M_d.
\end{equation}
$$

This equation (actually this equation **contains the K-correction** as the $L_\nu$ is defined in the way above) is the Eq. (\ref{eq:2}) in Andrew B. Blain et al., 2002 (2).  
Additionally, we can use Eq. (\ref{eq:9}) to reform the monochromatic flux:

$$
\begin{equation}\label{eq:14}
S_\nu = I_\nu \Omega_s=B_\nu {({\nu \over \nu_0})^\beta} {N \sigma \over D^2} = N {({\nu \over \nu_0})^\beta} {\sigma \over D^2} B_\nu .
\end{equation}
$$

We can also derive the relation between opacity and mass-absorption coefficient, which in fact can be rewritten from Eq.(\ref{eq:8}) as: $\kappa_\nu=\kappa_0{(\nu / \nu_0)}^\beta$, as below

$$
\begin{equation}\label{eq:15}
\tau_\nu=\kappa \rho s = Q_\nu \Rightarrow \kappa_\nu=\tau_\nu / (\rho s)= {Q_\nu \sigma \over \rho V} = {3 \over 4} {Q_\nu \over a \rho} .
\end{equation}
$$

This Eq.(\ref{eq:15}) is often used in observation. Using Eq.(\ref{eq:11}) we can express dust mass with the quantities above as

$$
\begin{equation}\label{eq:16}
M_d={S_\nu D^2 \over B_\nu \kappa_\nu}={4 a \rho D^2 S_\nu \over 3 Q_\nu B_\nu}
\end{equation}
$$

This formula is often used to calculate the dust mass from FIR/submm radiation.

## **References**

[1] L. Dunne and S. Eales, 2001, MNRAS, 327, 697,  
[2] Blain, A. W., Smail, I., Ivison, R. J., Kneib, J.P., Frayer, D. T. 2002, Phys. Rep., 369, 111.  
[3] Beelen, A., Cox, P., Benford, D. J., et al. 2006, ApJ, 642, 694.

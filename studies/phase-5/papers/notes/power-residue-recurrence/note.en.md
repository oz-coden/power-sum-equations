---
title: "A boundary correction for a prime-power residue-count recurrence"
author: "oz-coden"
date: "11 December 2026 — research note, not externally submitted"
---

## Abstract

Let $I_e$ count all $k$th-power residues modulo $p^e$, including nonunits, and put $I_0=1$. A recurrence stated in Mathar's 10 November 2017 note and discussed by Seraj in 2023 fails at $(p,k,e)=(2,2,3)$. We give a direct counterexample and prove that this is its only exception for primes $p$, positive integers $k$, and $e\ge k+1$. In particular, $e\ge k+2$ is a uniform sufficient range. The argument separates unit and nonunit images and reduces the recurrence to stabilization of unit-kernel sizes. This is a correction of the stated recurrence boundary, not a rejection of Seraj's general counting formula. Novelty and priority have not been established.

## 1. Definitions and the source statement

For $k\ge1$ and a prime $p$, define

$$
 I_e=\left|\{x^k\bmod p^e:x\in\mathbb Z/p^e\mathbb Z\}\right|\quad(e\ge0).
$$

The ring modulo $1=p^0$ has one residue, so $I_0=1$. For $e\ge1$, let $U_e$ count the images of units modulo $p^e$. No value of $U_0$ is needed. These are images of all residues or of units respectively; they must not be interchanged. Degree zero is outside this note.

Mathar [1, p. 11, Conjecture 6, equation (29), version dated 2017-11-10] gives, in this notation,

$$
 I_e=pI_{e-1}+I_{e-k}-pI_{e-k-1},\qquad e-k\ge1. \tag{1}
$$

The lower boundary $e=k+1$ requires $I_0$. Seraj [3, p. 3, section 2] rewrites this recurrence and relates it to his general counting formula. That formula, as stated in [2, Theorem 1.1] and [3, Theorem 1], has exponent $e\ge1$. Substitution of a formula with that domain into all four terms of (1) needs separate care when an exponent is zero. We test the recurrence with the natural image-count convention $I_0=1$; we make no claim about a source author's unstated intended modification.

## 2. Direct counterexample

For squares and powers of two the exact images are

$$
 R_2(1)=\{0\},\quad R_2(2)=\{0,1\},\quad
 R_2(4)=\{0,1\},\quad R_2(8)=\{0,1,4\}.
$$

Thus $(I_0,I_1,I_2,I_3)=(1,2,2,3)$, whereas the right side of (1) at $p=2,k=2,e=3$ is

$$2I_2+I_1-2I_0=4\ne3=I_3.$$

The condition $e-k\ge1$ is satisfied. This is the smallest admissible exception in the classification below: $2$ is the smallest prime, $k=1$ has no exception, and $3$ is the first admissible exponent for $k=2$. The accompanying `minimal_counterexample.py` reproduces the four sets with the standard Python library and no project dependencies.

## 3. Corrected proposition

**Proposition.** For every prime $p$, integer $k\ge1$, and integer $e\ge k+1$, with the preceding definitions,

$$
 D_e:=I_e-pI_{e-1}-I_{e-k}+pI_{e-k-1}
 =\begin{cases}-1,&(p,k,e)=(2,2,3),\\0,&\text{otherwise}.\end{cases} \tag{2}
$$

Consequently (1) holds uniformly for $e\ge k+2$. This is a sufficient range common to all $(p,k)$, not the optimal starting exponent for every fixed pair. No necessary-and-sufficient assertion for $e<k+1$ is made.

### 3.1. Separating unit and nonunit images

For $e\ge k$, unit images are units and nonunit images are divisible by $p^k$; the two sets are disjoint. Write a nonunit input as $x=pu$. When $e>k$, multiplication by $p^k$ is a bijection from $k$th-power images modulo $p^{e-k}$ onto these nonunit images modulo $p^e$. Injectivity follows by cancelling $p^k$ in a congruence modulo $p^e$, and every nonunit image is obtained from such a $u$. At $e=k$, all nonunit images are zero, so their number is $1=I_0$. Therefore

$$ I_e=U_e+I_{e-k}\qquad(e\ge k). \tag{3} $$

This includes $k=1$. The image separation is consistent with [2, Lemmas 2.2 and 2.3]; the boundary and the linear-degree case have been made explicit here. Apply (3) to $e$ and $e-1$ for $e\ge k+1$. Cancellation gives

$$D_e=U_e-pU_{e-1}. \tag{4}$$

### 3.2. Odd primes

The unit group modulo $p^t$ is cyclic for odd $p$. The kernel of its $k$th-power map has size $\gcd(k,(p-1)p^{t-1})$. Put $s=v_p(k)$ and $d=\gcd(k,p-1)$. The image-kernel identity yields

$$U_t=\frac{p-1}{d}\,p^{\max(t-1-s,0)}\qquad(t\ge1). \tag{5}$$

For adjacent exponents with $e\ge s+2$, (5) gives $U_e=pU_{e-1}$. To see that our range suffices, if $s>0$ then $p^s\le k$ and $p^s\ge s+1$, so $s\le k-1$; for $s=0$ the same bound holds for $k\ge1$. Hence $e\ge k+1$ implies $e\ge s+2$. Equation (4) is zero for all odd primes.

### 3.3. Powers of two and odd degree

The unit group modulo $2^t$ is a finite $2$-group. Raising its elements to an odd power is an automorphism. Thus

$$U_t=2^{t-1}\qquad(t\ge1).$$

In the required range $e\ge k+1\ge2$, this gives $U_e=2U_{e-1}$, including $k=1,e=2$.

### 3.4. Powers of two and even degree

Let $s=v_2(k)\ge1$. We have $U_1=U_2=1$. For $t\ge3$, the structure

$$ (\mathbb Z/2^t\mathbb Z)^\times\cong C_2\times C_{2^{t-2}} $$

and the kernel size on each cyclic factor give

$$ U_t=2^{\max(t-2-s,0)}. \tag{6} $$

At $e=3$, $U_3-2U_2=-1$. Since $e\ge k+1$ and $k$ is positive and even, this case forces $k=2$.

For $e\ge4$, formula (6), also giving the correct value at $t=2$, shows that

$$ U_e=2U_{e-1}\quad\Longleftrightarrow\quad e\ge s+3. $$

If $k=2$, this holds for every $e\ge4$. If $k\ge4$ is even, then $s\le k-2$: it is immediate for $s=1$, and for $s\ge2$ use $s\le2^s-2\le k-2$, with the first inequality proved by induction from $s=2$. Consequently $e\ge k+1$ implies $e\ge s+3$. These cases exhaust all primes and positive degrees. Together with the direct calculation in section 2, they prove (2). $\square$

## 4. Compatibility with the general formula

For $k\ge2,e\ge1$, define

$$
 \alpha=\frac{p-1}{\gcd(k,p-1)},\qquad
 \beta=\begin{cases}v_p(k),&p\text{ odd},\\0,&p=2,\ k\text{ odd},\\v_2(k)+1,&p=2,\ k\text{ even},\end{cases}
$$

and let $\gamma\in\{1,\ldots,k\}$ be congruent to $e$ modulo $k$. Seraj's formula [2, Theorem 1.1; 3, Theorem 1] is

$$ I_e=1+\alpha\left(p^{k-\beta-1}\frac{p^e-p^\gamma}{p^k-1}
                  +\left\lceil p^{\gamma-\beta-1}\right\rceil\right). \tag{7} $$

For completeness, the same formula follows directly from the valuation layers of nonzero images. For all $t\ge1$, (5)–(6) give $U_t=\alpha p^{\max(t-\beta-1,0)}$. Here $\beta\le k$: for odd primes use $v_p(k)\le k-1$; for $p=2$ and even $k$, the bounds in section 3.4 give $v_2(k)+1\le k$, including $k=2$. The layers with image valuation $kj$ are disjoint, and hence

$$ I_e=1+\sum_{j=0}^{\lfloor(e-1)/k\rfloor}U_{e-jk}. $$

Writing $e=\gamma+hk$, all terms except the final $U_\gamma$ have $t\ge\gamma+k\ge\beta+1$. Summing their ordinary geometric series gives the first term inside the parentheses of (7); $U_\gamma=\alpha\lceil p^{\gamma-\beta-1}\rceil$ gives the last. This proves compatibility by an identity, in addition to the finite comparisons.

At $p=2,k=2$ it yields $I_1=2,I_2=2,I_3=3$, agreeing with direct computation. Exponent zero is handled by its definition, not by claiming that the published domain of (7) includes it. Thus the counterexample does not contradict (7). The unit/nonunit proof above establishes the corrected recurrence without assuming that recurrence or inferring an infinite statement from a finite experiment.

## 5. Reproduction and limits of verification

`verify_finite.py` compares successive modular multiplication against unit-group/valuation counts, and compares the closed formula using exact rational arithmetic. Its declared finite grid uses $p\in\{2,3,5,7,11,13\}$, $1\le k\le16$ and $p^e\le4096$. These comparisons check implementations and examples; they do not prove uniqueness of the exception. Section 3 provides the general ordinary proof.

The ordinary proof, finite checks and source correspondence have passed independent AI mathematical evaluation. The general proposition has not been formally verified in Lean or another proof assistant, and has not undergone human expert peer review. AI assisted literature inspection, drafting, translation and checking. Agreement between AI assessments is not a substitute for either a proof or expert review.

## 6. Prior work and publication status

The count of all power residues must be distinguished from the count within the unit group. Earlier counting work includes Stangl's square case [4], Ji's 2001 work [5], and Korolev's 2010 work [6]. Seraj [3, p. 2] explicitly relates his unified formula to these predecessors. Full text of [1]–[3] was obtained, and the relevant definitions, formulas and recurrence passages were inspected; only bibliographic information or selected indexed material for [4]–[6] was obtained. Their complete treatment of the specific boundary has therefore not been excluded.

A public Zenodo version listing for [3] returned one version, record 8283150, at the retrieval date. Its PDF agrees byte for byte with the journal-hosted copy. The journal's 2023 contents and the author's public publications page did not display a correction beside the inspected article entry. These bounded checks do not establish that no correction exists. A 2026 article by Gowtham, Singh and Ramesh [7] concerns related prime-power counts; its official abstract and references were inspected, but its full text was unavailable through the inspected open route. Whether it covers this exception remains unverified.

No claim of a new discovery or priority is made. No author inquiry or external submission has been performed. The note is prepared for further literature comparison and human expert assessment. Version-specific source hashes and inspection records are distributed separately from the mathematical text; third-party PDFs are not bundled.

## References

1. R. J. Mathar, *Size of the Set of Residues of Integer Powers of Fixed Exponent*, version 2017-11-10, p. 11, Conjecture 6, (29). <https://oeis.org/A293482/a293482.pdf>.
2. S. Seraj, *Counting general power residues*, Notes on Number Theory and Discrete Mathematics **28**(4) (2022), 730–743. DOI: [10.7546/nntdm.2022.28.4.730-743](https://doi.org/10.7546/nntdm.2022.28.4.730-743).
3. S. Seraj, *Resolution of Mathar's conjectures on counting power residues*, INTEGERS **23** (2023), A62. DOI: [10.5281/zenodo.8283150](https://doi.org/10.5281/zenodo.8283150).
4. W. D. Stangl, *Counting Squares in $\mathbb Z_n$*, Mathematics Magazine **69**(4) (1996), 285–289. DOI: [10.1080/0025570X.1996.11996456](https://doi.org/10.1080/0025570X.1996.11996456). Original text not obtained in this investigation.
5. Ji Chungang (as cited), *The number of kth power residues modulo m*, J. Nanjing Norm. Univ. Nat. Sci. Ed. **24**(1) (2001), 1–2. Bibliography checked in [3]; original text not obtained.
6. M. A. Korolev, *On the average number of power residues modulo a composite number*, Izvestiya: Mathematics **74**(6) (2010), 1225–1254. DOI: [10.1070/IM2010v074n06ABEH002522](https://doi.org/10.1070/IM2010v074n06ABEH002522). Full-text inspection incomplete.
7. R. Gowtham, A. Singh and V. P. Ramesh, *A note on the congruence $x^k\equiv a\pmod n$*, Czechoslovak Mathematical Journal **76**(4) (2026), 1183–1188. DOI: [10.21136/CMJ.2026.0032-25](https://doi.org/10.21136/CMJ.2026.0032-25). Abstract/metadata inspected; full text not obtained.

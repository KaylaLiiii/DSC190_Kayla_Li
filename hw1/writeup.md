\documentclass[11pt]{article}

\usepackage[margin=1in]{geometry}
\usepackage{amsmath, amssymb, amsthm, mathtools}
\usepackage{enumitem}
\usepackage{graphicx}
\usepackage{float}
\usepackage{booktabs}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{setspace}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{array}
\usepackage{mdframed}


\setlength{\parindent}{0pt}
\setlength{\parskip}{0.8em}
\singlespacing

\pagestyle{fancy}
\fancyhf{}
\rhead{DSC 190/291 --- HW1}
\lhead{Kayla Li}
\rfoot{\thepage}

\titleformat{\section}{\large\bfseries}{\thesection.}{0.5em}{}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection.}{0.5em}{}

\newcommand{\R}{\mathbb{R}}
\newcommand{\E}{\mathbb{E}}
\newcommand{\sign}{\operatorname{sign}}
\newcommand{\blankspace}{\vspace{3cm}}
\newcommand{\medblank}{\vspace{2cm}}
\newcommand{\smallblank}{\vspace{1cm}}

\begin{document}

\begin{center}
    {\LARGE \textbf{DSC 190/291: Learning Theory}}\\[0.5em]
    {\Large Assignment 1}\\[1em]
    \textbf{Name:} Kayla Li\\
    \textbf{Course:} DSC 190/291, Spring 2026\\
    \textbf{Instructor:} Tianhao Wang\\
\end{center}

\hrule
\section*{Part A: Repository Setup }
Repository link: \url{https://github.com/KaylaLiiii/DSC190_Kayla_Li.git}
\section*{Part B: Theory Problem}

\subsection*{Question 1. From continuous thresholds to a finite class.}

We define a finite grid $G \subseteq [0,1]$ with points spaced at intervals of $\Delta:
G = \{0, \Delta, 2\Delta, \dots, k\Delta\}$ where $k = \lfloor 1/\Delta \rfloor$ and we ensure $1 \in G$.

Thus, the number of elements in the grid is: $|G| = \left\lceil \frac{1}{\Delta} \right\rceil + 1$.

Let $\theta^* \in [0,1]$ be the true threshold. By the $\Delta$-separation assumption, every $x_t$ satisfies $|x_t - \theta^*|\ge \Delta$. This means no data points exist in the open interval $(\theta^* - \Delta, \theta^* + \Delta)$. Since our grid $G$ has a maximum spacing of $\Delta$, there must be at least one grid point $\tilde{\theta} \in G$ that falls within the closed interval $[\theta^* - \Delta, \theta^* + \Delta]$. 

If $\tilde{\theta} \in [\theta^* - \Delta, \theta^* + \Delta]$, then for any $x_t$, the relative order of $x_t$ compared to $\tilde{\theta}$ is the same as its order compared to $\theta^*$. Thus, $h_{\tilde{\theta}}(x_t) = h_{\theta^*}(x_t) = y_t$ for all $t$.

Using the Halving Algorithm on the finite class $\mathcal{H}_G$, the number of mistakes $M$ is bounded by:
$$M \le \log_2 |\mathcal{H}_G| = \log_2 |G| = \log_2 \left( \left\lceil \frac{1}{\Delta} \right\rceil + 1 \right)$$This gives us a mistake bound of order $O(\log(1/\Delta))$.

\newpage
\subsection*{Question 2. A positive margin from separation.}

Choose a 2D feature map $\phi(x) = \begin{bmatrix} x \\ 1 \end{bmatrix}$, then the weight vector $w = \begin{bmatrix} 1 \\ -\theta^* \end{bmatrix}$ such that $\langle w, \phi(x) \rangle = x - \theta^*$. Since $u^*$ is a unit vector, $u^* = \frac{w}{\|w\|} = \frac{1}{\sqrt{1 + (\theta^*)^2}} \begin{bmatrix} 1 \\ -\theta^* \end{bmatrix}.$

From the lecture notes, we know that the margin for a unit-norm separator $u^*$ is defined as: $\gamma = \min_{t} y_t \langle u^*, \phi(x_t) \rangle$. Since $y_t = \text{sign}(x_t - \theta^*)$  and we chose $\phi(x_t) = \begin{bmatrix} x_t \\ 1 \end{bmatrix}$, 
$$\gamma =\min_{t} \text{sign}(x_t - \theta^*) \left\langle \frac{1}{\|w\|} \begin{bmatrix} 1 \\ -\theta^* \end{bmatrix}, \begin{bmatrix} x_t \\ 1 \end{bmatrix} \right\rangle = \frac{\text{sign}(x_t - \theta^*) (x_t - \theta^*)}{\|w\|} = \frac{|x_{t} - \theta^{*}|}{\sqrt{1 + (\theta^{*})^{2}}}.$$

We know from our $\Delta$-separated assumption that the distance between any point and the threshold is at least $\Delta$. This allows us to say:
$\gamma \ge \frac{\Delta}{\sqrt{1 + (\theta^{*})^{2}}}$. Since $\theta^* \in [0, 1]$, the denominator $\sqrt{1 + (\theta^*)^2}$ reaches its maximum at $\theta^* = 1$, this gives us the lower bound of the margin $$\gamma \ge \frac{\Delta}{\sqrt{2}}$$. This indicates the absolute constant that works for any $\Delta$-separated sequence $c = 1/\sqrt{2}$.

Since our feature map $\phi(x) = \begin{bmatrix} x \\ 1 \end{bmatrix}$ and we are looking at the interval $x \in [0, 1]$, we can find the norm bound $$\|\phi(x)\| = \sqrt{x^2 + 1} \leq \sqrt{2} =R.$$

The Perceptron theorem states that the number of mistakes $M$ is at most:$M \le \frac{R^2}{\gamma^2}$, plugging in $R=\sqrt{2}$ and $\gamma \ge \frac{\Delta}{\sqrt{2}}$ gives us $$M \le \frac{(\sqrt{2})^2}{(\frac{\Delta}{\sqrt{2}})^2} = \frac{2}{\frac{\Delta^2}{2}} = \frac{4}{\Delta^2}$$. Thus, the final mistake bound of order is $O(1/\Delta^2)$.



\newpage
\subsection*{Question 3. Comparison and interpretation.}
From the lecture, continuous thresholds admit infinite mistakes because the hypothesis class of linear classifiers is infinite—there are uncountably many choices of $(w,\theta)$. We cannot directly apply the Halving algorithm.
However, by using a finite grid $G$, we restricted the hypothesis class to a finite size, allowing the Halving algorithm to guarantee a finite mistake bound. 

The difference in the bounds ($O(\log(1/\Delta))$ vs. $O(1/\Delta^2)$) comes from how each algorithm learns from a mistake:
\begin{enumerate}
    \item 
    Halving is Information-Theoretic: It maintains a Version Space—the set of all hypotheses that haven't been proven wrong yet. Every time it makes a mistake, it is guaranteed to throw away at least half of the remaining candidates. This exponential reduction is what gives us that logarithmic $\log$ bound.
    \item 
    Perceptron is Geometric: It doesn't track a set of candidates. Instead, it has a single weight vector $w$ that it nudges toward the correct label whenever it fails. It makes progress by getting more aligned with the true separator $w^*$ . This progress is limited by the tightness of the gap (the margin $\gamma$), leading to the $1/\gamma^2$ bound .
\end{enumerate}
The Halving algorithm is more efficient in terms of mistakes because it exploits the fact that we've restricted ourselves to a finite grid. The Perceptron is more flexible because it works directly with continuous values and doesn't need to know the grid in advance.


\newpage
\subsection*{Question 4. Optional strengthening: audit an AI proof.}

An AI assistant gives the following argument:

\begin{quote}
Because every example is at least $\Delta$ away from the true threshold, continuous thresholds effectively form a class of size $O(1/\Delta)$. Therefore any online learner, including Perceptron, must make at most $O(\log(1/\Delta))$ mistakes on every $\Delta$-separated threshold-realizable sequence.
\end{quote}

The mathematical problems with this argument:
\begin{enumerate}
    \item 
    Conflating the Problem with the Algorithm: The AI assistant claims that because a gap exists, the class effectively becomes finite. But the hypothesis class $\mathcal{H}$ of continuous thresholds is still infinite—there are uncountably many decimal points between 0 and 1. While we chose to use a finite grid for the Halving algorithm, the actual problem doesn't force every learner to use that grid.
    \item 
    Algorithm-Specific Bounds : It says any learner, including Perceptron, must make $O(\log(1/\Delta))$ mistakes. This is incorrect. Mistake bounds depend on how the algorithm works. As we calculated in question 2, the Perceptron has a geometric bound of $O(1/\Delta^2)$. Just because a better bound exists for one algorithm (Halving) doesn't mean a different algorithm (Perceptron) automatically achieves it.
\end{enumerate}
Corrected statement: For any $\Delta$-separated threshold-realizable sequence, there exists a specific online learner that makes at most $O(\log(1/\Delta))$ mistakes.

Proof: By constructing a grid $G = \{0, \Delta, 2\Delta, \dots, 1\}$, we obtain a finite hypothesis class $\mathcal{H}_G$ of size $|G|\approx 1/\Delta$. The $\Delta$-separation guarantee ensures that at least one $\tilde{\theta} \in G$ is consistent with the entire sequence (Realizability). Applying the Halving algorithm mistake bound, $M \le \log_2 |\mathcal{H}_G|$, yielding a bound of $O(\log(1/\Delta))$ .

\newpage

\section*{Part C: Perceptron --- Implementation and Experiments}

In lecture, we proved that the Perceptron makes at most $\frac{R^2}{\gamma^2}$
mistakes on data that is linearly separable with margin $\gamma$ and bounded $\|x_t\| \le R$.
\subsection*{Implementation Summary}

I implemented the Perceptron algorithm in \texttt{hw1/perceptron.py} (line 6). The function \texttt{predict(w, x)} returns $+1$ when $\langle w, x \rangle \ge 0$ and $-1$ otherwise. The main routine, \texttt{perceptron(X, y, max\_passes=1)}, initializes $w = 0$, processes the data sequentially, updates the weight vector only on mistakes according to $w \leftarrow w + yx$, counts the total number of mistakes, and records a history of predictions and updates for verification.

The data generation and experimental procedures are implemented in \texttt{hw1/experiments.py} (line 14). This file includes the construction of the true separator, the synthetic data generator with controlled margin and norm, the empirical margin computation, the three experiment pipelines, the plotting utilities, and a \texttt{main()} function that executes all experiments and saves the resulting plots.

\subsection*{1. How I generate data with known margin $\gamma$ and norm bound $R$}

I generate synthetic data by first sampling a random unit vector $u$, which serves as the unknown separating hyperplane. Then I sample candidate points inside the Euclidean ball of radius $R$, ensuring that $\|x\| \le R$. I keep only those points satisfying $|\langle u, x \rangle| \ge \gamma$, and label them using $y = \operatorname{sign}(\langle u, x \rangle)$, assigning $+1$ when the score is nonnegative and $-1$ otherwise.

This construction guarantees that all examples satisfy the norm constraint and have empirical margin at least $\gamma$. The key design choices in this process include:
\begin{itemize}
    \item the separator $u$,
    \item the radius $R$,
    \item the target margin $\gamma$,
    \item the dimension $d$,
    \item the sample size $n$,
    \item the sampling distribution within the ball,
    \item and a random seed for reproducibility.
\end{itemize}

\subsection*{2. How does $M$ scale with $1/\gamma^2$?}

The margin experiment is implemented in \texttt{hw1/experiments.py} (line 154), and the plot is saved as \texttt{mistakes\_vs\_inv\_gamma\_sq.png}. Empirically, the average number of mistakes increases as $1/\gamma^2$ increases:

\begin{center}
\begin{tabular}{ccc}
\toprule
$\gamma$ & $1/\gamma^2$ & Avg. mistakes \\
\midrule
0.700 & $\approx 2.04$ & 1.000 \\
0.500 & 4.00 & 1.500 \\
0.350 & $\approx 8.16$ & 2.500 \\
0.250 & 16.00 & 3.500 \\
0.200 & 25.00 & 3.625 \\
\bottomrule
\end{tabular}
\end{center}

The plot shows the expected qualitative relationship: as the margin decreases (and $1/\gamma^2$ increases), the number of mistakes grows. This is consistent with the theoretical bound $M \le R^2 / \gamma^2$.
\begin{figure}[H]
            \centering
            \includegraphics[width=0.75\linewidth]{mistakes_vs_inv_gamma_sq.png}
            \label{fig:placeholder}
        \end{figure}
        
\subsection*{3. Is the bound $R^2/\gamma^2$ tight?}

In these experiments, the Perceptron performs significantly better than the theoretical upper bound. For example, when $\gamma = 0.2$, the bound is $25$, while the observed average mistake count is approximately $3.625$. Similarly, when $\gamma = 0.25$, the bound is $16$, while the observed average is $3.5$.

Thus, the bound appears loose in practice on these synthetic datasets. However, this does not contradict the theorem: it is a worst-case upper bound, and these experiments use randomly generated data rather than adversarial sequences.

\subsection*{4. Dependence on dimension $d$}

The dimension experiment is implemented in \texttt{hw1/experiments.py} (line 283), and the plot is saved as \texttt{mistakes\_vs\_dimension.png}. With $\gamma = 0.25$ and $R = 1$, the observed averages were:

\begin{center}
\begin{tabular}{cc}
\toprule
Dimension $d$ & Avg. mistakes \\
\midrule
2 & 1.875 \\
5 & 3.375 \\
10 & 4.250 \\
20 & 4.250 \\
40 & 5.000 \\
\bottomrule
\end{tabular}
\end{center}

There is some increase in mistakes as dimension grows, but the effect is relatively mild compared to the effect of decreasing $\gamma$. This is consistent with the theory: the Perceptron mistake bound depends on $R$ and $\gamma$, not explicitly on $d$. The observed variation likely arises from geometric and sampling effects rather than a fundamental dependence on dimension.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.7\textwidth]{mistakes_vs_dimension.png}
\end{figure}

\subsection*{5. Behavior as $\gamma \to 0$}

The small-margin experiment is implemented in \texttt{hw1/experiments.py} (line 387), with plot \texttt{mistakes\_vs\_gamma\_small.png}. The observed averages were:

\begin{center}
\begin{tabular}{cc}
\toprule
$\gamma$ & Avg. mistakes \\
\midrule
0.4000 & 2.125 \\
0.2500 & 2.750 \\
0.1500 & 5.000 \\
0.1000 & 5.750 \\
0.0700 & 6.125 \\
0.0500 & 7.500 \\
\bottomrule
\end{tabular}
\end{center}

As $\gamma$ decreases, the number of mistakes increases. This matches the theoretical bound, since $R^2/\gamma^2$ diverges as $\gamma \to 0$. Geometrically, smaller margin means data points lie closer to the decision boundary, making classification harder.

This also aligns with the threshold counterexample from lecture: when points can lie arbitrarily close to the threshold (i.e., margin approaches zero), the learning problem becomes significantly more difficult, and guarantees based on margin become weak or vacuous.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.7\textwidth]{mistakes_vs_gamma_small.png}
\end{figure}
\subsection*{6. Verification of AI-generated code}

To ensure correctness, I implemented explicit verification checks in both \texttt{hw1/perceptron.py} (line 65) and \texttt{hw1/experiments.py} (line 122). The tests include:

\begin{itemize}
    \item verifying predictions are always in $\{-1, +1\}$,
    \item checking that weights change only on mistakes,
    \item validating a hand-worked update sequence,
    \item confirming that generated data satisfies $\|x\| \le R$,
    \item confirming that empirical margin is at least $\gamma$.
\end{itemize}

These checks help detect subtle bugs such as:
\begin{itemize}
    \item returning $0$ instead of $+1$ for zero score,
    \item updating weights on correct predictions,
    \item using an incorrect update rule,
    \item mis-encoding labels,
    \item generating data that violates the norm or margin constraints.
\end{itemize}

More broadly, I verified correctness by ensuring the implementation aligns with the mathematical definitions from lecture, rather than relying solely on the code executing without errors.


\subsection*{Discussion of Findings}
The experiments are consistent with the Perceptron mistake bound: as the margin $\gamma$ decreases, the number of mistakes increases, and mistakes grow roughly with $1/\gamma^2$. However, the bound $R^2/\gamma^2$ appears loose in practice, as the observed mistakes are much smaller than the theoretical upper bound.

When varying the dimension $d$ while keeping $\gamma$ and $R$ fixed, the number of mistakes changes only mildly, suggesting that margin plays a more important role than dimension. As $\gamma \to 0$, mistakes increase significantly, reflecting the fact that points lie closer to the decision boundary.

Overall, the results support the lecture insight that margin is the key factor controlling the difficulty of online learning with the Perceptron.


\vfill
\begin{center}
    \textit{End of Homework 1 }
\end{center}

\end{document}

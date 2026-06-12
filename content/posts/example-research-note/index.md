---
title: "Example research note"
date: 2026-06-12T00:00:00Z
description: "A draft demonstrating equations, code, figures, footnotes, and BibTeX citations."
tags:
  - deep-learning
  - optimization
draft: true
math: true
comments: true
---

This draft is starter content. It demonstrates the complete research-writing
workflow and should be replaced with a real note before publication.

Modern representation learning often combines residual parameterizations
[@he2016deep] with attention-based sequence models [@vaswani2017attention].
The practical question is not only whether a model can fit the data, but how
its optimization behaves under controlled changes.

## A compact objective

For a model \(f_\theta\), a regularized empirical objective can be written as

\[
\mathcal{L}(\theta)
= \frac{1}{N}\sum_{i=1}^{N}\ell(f_\theta(x_i), y_i)
+ \lambda \lVert \theta \rVert_2^2.
\]

The important experimental detail is to change one factor at a time.[^control]

```python
def train_step(model, batch, optimizer):
    optimizer.zero_grad(set_to_none=True)
    prediction = model(batch.inputs)
    loss = model.loss(prediction, batch.targets)
    loss.backward()
    optimizer.step()
    return loss.detach()
```

![A deliberately simple placeholder for a training curve.](loss-curve.svg)

## Reporting

A useful note records the hypothesis, the intervention, uncertainty across
seeds, and failure cases. A single best validation score is rarely enough.

[^control]: Record seeds, data versions, and evaluation code alongside the result.

---
epoch: 1793875847475
mode: agent
backendId: codex
sessionId: "01a1ab54-b777-7910-8262-ab080ec033f0"
agentLabel: "I want to go over some parts that i don't understand about i…"
usage: '{"usedTokens":34756,"contextWindow":828400,"updatedAt":1793876988109}'
tags:
  - copilot-conversation
---

**user**: I want to go over some parts that i don't understand about in this lecture on BDD
[Timestamp: 2026/11/05 11:50:47]

**ai**: I’ll read [[Binary Decision Diagrams]] so we can work through your questions using the lecture’s notation.
I’ve read [[Binary Decision Diagrams]]. Send me the first passage, formula, or diagram you find confusing, and we’ll work through it step by step with a concrete example.
[Timestamp: 2026/11/05 11:50:47]

**user**: why is it called ROBDD
[Timestamp: 2026/11/05 12:08:24]

**ai**: **ROBDD** stands for **Reduced Ordered Binary Decision Diagram**. Each part describes a property of the graph:

- **Binary Decision Diagram:** each internal node tests a Boolean variable, with two outgoing edges: one for **0**, one for **1**. Following these tests leads to a terminal containing the function’s result, **0 or 1**.
- **Ordered:** variables are tested in the same fixed order along every path. With order $a<b<c$, you may skip $b$, but you cannot test $c$ and then $b$.
- **Reduced:** we simplify the graph using two rules:
  1. Remove a test if both outgoing edges lead to the same child—the answer does not depend on that test.
  2. Merge nodes that test the same variable and have identical corresponding children—they represent the same remaining function.

These restrictions give a useful guarantee: **for a fixed variable order, each Boolean function has a unique ROBDD**, up to how the graph is drawn or its nodes are named.
[Timestamp: 2026/11/05 12:08:24]

**user**: what is DAG and SOP
[Timestamp: 2026/11/05 12:09:32]

**ai**: **DAG = Directed Acyclic Graph.**

- **Directed:** edges have a direction, from a node to a child.
- **Acyclic:** following edges can never bring you back to the same node.

A BDD is a DAG because different paths can **share the same subgraph**. In a tree, those shared parts would need to be duplicated.

**SOP = Sum of Products.** It describes a Boolean expression written as an **OR of AND terms**. For example:

$$
f=a\overline b+bc
$$

Here, “sum” means OR ($+$), and “product” means AND (juxtaposition). The two product terms are $a\overline b$ and $bc$.

The connection to BDDs is that **each path from the root to terminal 1 gives a product term**: taking the 1-edge contributes $x$, and taking the 0-edge contributes $\overline x$. OR together all those accepting paths, and you get an SOP expression for the function.
[Timestamp: 2026/11/05 12:09:32]
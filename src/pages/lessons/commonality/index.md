---
title: Commonality: finding copies that should be one
description: How to find code that was copied and renamed, decide which copies to merge, and merge them without changing a public API. Covers a test of eight clone detectors, the merge rules, and a proposed check.
---

# Commonality: finding copies that should be one

Coding agents copy well. Ask for a second report like the first, and the agent copies the method into a new class and renames the nouns. Both versions work. Then someone fixes a bug in one of them.

{% call status() %}
{{ tag("runs") }} We audited one Python service of about 465,000 lines and tested eight detectors on it, on December 29, 2026. {{ tag("proposal") }} The check described at the end is not built yet. We plan to add it to [house-rules](../../tools/house-rules/index.html).
{% endcall %}

## What a renamed copy looks like

These two methods are made up, but the pattern is the one we found. The first counts orders by customer:

```python
return cls(
    customers=[
        CustomerCount(
            customer_id=customer.customer_id,
            customer_name=customer.customer_name,
            order_count=customer.order_count,
            percentage=share(customer.order_count, result.total_orders),
        )
        for customer in result.customers
    ],
    total_orders=result.total_orders,
    total_customers=result.total_customers,
)
```

The second counts them by product. Only the noun changes:

```python
return cls(
    products=[
        ProductCount(
            product_id=product.product_id,
            product_name=product.product_name,
            order_count=product.order_count,
            percentage=share(product.order_count, result.total_orders),
        )
        for product in result.products
    ],
    total_orders=result.total_orders,
    total_products=result.total_products,
)
```

A duplicate check that compares whole lines finds almost nothing here, because nearly every line contains the noun. Research calls this *code clone detection*, and it sorts copies into four types:

{% call table("Type", "What it means", "Found by comparing lines?") %}
1 | The same code, apart from spacing and comments | Often
2 | The same structure with other names or values, as above | No
3 | Type 2, with a few statements added or changed | No
4 | Different code that does the same thing | No, and we did not test for it
{% endcall %}

## What to look for

Our audit looked for five kinds of commonality. A detector reports copied code without saying which kind it is. Our own scanner sorts the copies, because it reads classes and fields.

{% call table("Kind", "Example", "Usual fix") %}
Sibling methods with renamed fields | The two methods above | A generic function
Parallel classes | The same fields in the same order, with one noun changed | One generic record, for internal classes only
Repeated field declarations | The same `Field(...)` in many models | An `Annotated` alias, which leaves the schema alone
Functions that differ only by a type | The same query for six tables | A function with a type variable
Repeated blocks in route handlers | The same `except` block in every route | One handler for the whole app
{% endcall %}

The scanner reported 759 groups in that service. It graded 323 of them as worth acting on, and estimated that merging them would remove about 4,500 lines. The largest finding was error handling: 110 copies of a similar `except` block across 24 route files.

## From a report to a merge

{% call figure(176,
     title="From a report to a merge",
     desc="Five stations from left to right: find, rank, judge, merge and lock. A tool does the first two, a person decides at the third, the agent does the fourth and a check holds the fifth. A long return track leads from lock back to find for the next group of copies.",
     caption="Tools do the first two steps well. The third one needs a person.") %}
{{ line("types", "M72 116H664") }}
{{ loop("M664 106V52l-10 -10H82l-10 10V88") }}
{{ note(368, 28, "next group of copies") }}
{{ stop(72, 116) }}
{{ stop(220, 116) }}
{{ stop(368, 116) }}
{{ stop(516, 116) }}
{{ stop(664, 116) }}
{{ label(72, 150, "1. Find", "a detector") }}
{{ label(220, 150, "2. Rank", "size and repeats") }}
{{ label(368, 150, "3. Judge", "merge or leave") }}
{{ label(516, 150, "4. Merge", "the right shape") }}
{{ label(664, 150, "5. Lock", "lower the count") }}
{% endcall %}

## 1. Find: use a tool that ignores names

We gave each detector 30 copies that we already knew about. Seven of them were renamed.

{% call table("Detector", "Renamed copies", "All copies", "Time", "Reports") %}
jscpd 5.5, told to ignore names and literals | 7 of 7 | 30 of 30 | 0.9 s | 7,256
Our own scanner | 7 of 7 | 30 of 30 | 3.9 s | 758
Clone Digger, at distance 20 | 7 of 7 | 30 of 30 | 52 s | 583,069
pyDoppelgangerHunt, with `--complex-expressions` | 7 of 7 | 26 of 30 | 126 s | 6,902
PyChase | 7 of 7 | 26 of 30 | 39 s | 50,832
Our line-based check | 0 of 7 | 16 of 30 | 1.8 s | 6,082
PMD CPD | 0 of 7 | 14 of 30 | 3.2 s | 3,894
pylint's `symilar` | 0 of 7 | 11 of 30 | 425 s | 881
jscpd 5.5, default settings | 0 of 7 | 8 of 30 | 0.5 s | 1,054
{% endcall %}

Every tool that ignores names found all seven renamed copies. Every tool that compares names found none. jscpd appears twice because two flags move it from the last row to the first:

```
npx -y jscpd@5.5.0 src -f python --ignore-identifiers --ignore-literals
```

We ran it on the two methods above. With the flags it reports the pair, and without them it reports nothing.

Check that a flag does something before you rely on it. PMD CPD accepts the same two flags for Python, and its report is identical with and without them.

We had written our own scanner before we ran this test, and jscpd found the same 30 copies in a quarter of the time.

[Testing eight clone detectors](detector-test/index.html) has the full results: how we scored them, how each tool works, and which settings catch you out. The 30 copies, the script and the raw output are in the [clone-bench example](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench) in our repository, so you can run the test yourself.

**The lesson:** adopt the detector, and own the judgment. Try the existing tools, with their options, before you build one. Spend the effort on the steps below, which no tool does for you.

## 2. Rank: most reports are noise

Reviewer agents judged samples of the reports without knowing which tool made them. Of 90 reports picked at random, 10 were worth merging. The largest reports were better: 6 of the top 10 from jscpd, and all 10 from pyDoppelgangerHunt. The [verdicts for each tool](detector-test/index.html#precision-are-the-reports-worth-merging) are on the test page.

Four things separate a copy worth merging from a coincidence:

- **Size.** A copied function of 60 lines is worth more than a copied block of six.
- **Repetition.** A block of five lines looks trivial until it appears 57 times.
- **What differs.** Copies that differ by one noun or one type are usually worth merging. Two lists of unrelated fields only look alike.
- **The package.** Two packages that ship separately cannot always share code, so a pair across them is often deliberate.

## 3. Judge: merge it or leave it

A copy is not always a mistake. One [study of cloned code](https://doi.org/10.1007/s10664-008-9076-6) judged up to 71 per cent of the clones it looked at to be good for maintenance. Leave the copies alone when:

- the shared part is two lines
- the copies sit in packages that cannot import each other
- the code is about to be removed
- the copies are layers that are kept apart on purpose, such as a database row and an API model

Merge them when a fix to one would have to be made in the others. In [another study](https://arxiv.org/abs/1701.05472), about half of the unintended differences between clones were faults.

## 4. Merge: keep the public shape

"Move it to a base class" is the usual advice, and in a Pydantic codebase it can change your API. Pydantic puts inherited fields first. We ran the same model three ways, with Pydantic 2.11:

{% call table("How the model is written", "The JSON it produces") %}
All fields in the class | `{"customers":["a"],"total_orders":1}`
`total_orders` moved to a base class | `{"total_orders":1,"customers":["a"]}`
A mixin that has methods and no fields | `{"customers":["a"],"total_orders":1}`
{% endcall %}

The OpenAPI schema changes in the same way. A shared field also needs one name, so `customers` and `products` would both become something like `items`. Our merge rules follow from that:

{% call table("Where the copies are", "How to merge them", "What users of the API see") %}
Internal records | One generic record | No change
Public models | Keep the classes and their field names. Share the steps through a generic function, or a mixin without fields | No change
Public models, with a base class that holds the fields | Only if the owner of the API accepts it | A new key order and a new schema
{% endcall %}

For the two methods above, the internal records become one `OrdersByGroup`, and one generic function builds the rows:

```python
def count_rows[Row](result: OrdersByGroup, make: Callable[[GroupCount, float], Row]) -> list[Row]:
    return [make(group, share(group.order_count, result.total_orders)) for group in result.groups]
```

Each public class keeps its own names and passes in a small function that builds its row. The JSON stays the same.

## 5. Lock: a count that only falls {{ tag("proposal") }}

The check would work like the other [house rules](../../tools/house-rules/index.html): one command for the hook, `make` and CI, with a ceiling that may only fall. The audit and the test suggest how to build it:

- **Adopt the detector.** Let jscpd find the copies. Write only the part that groups and ranks them and marks public modules.
- **Start with a report.** Let it block nothing until the thresholds stop moving.
- **Count copies.** A count of lines would move with every small edit.
- **List the deliberate copies.** Give each one a reason, and only ever shorten the list.
- **Leave the merge to a person.** The check counts, and a reviewer decides what to merge and how.

## What we don't know

This was one codebase. Each sample held ten reports and each report had one judge, so read those numbers as most, half or few. The 30 known copies came from an audit that used our own scanner, which favours it in the detector table. Times come from one laptop with other work running. You can [rerun the 30 copies](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench), but not the results for the whole codebase, because that code is private.

{% call sources() %}
The test: [clone-bench](https://github.com/miri-whl/edlc/tree/main/examples/clone-bench), with the copies, the commands, the raw output and [a verdict for each judged report](https://github.com/miri-whl/edlc/blob/main/examples/clone-bench/results/judged.csv)
Two internal reports, an audit of repeated code and an evaluation of clone detectors, both dated December 29, 2026: jscpd 5.5.0, pyDoppelgangerHunt at commit `b9966dd`, Clone Digger at `db4aa59`, PyChase at `aa2548e`, PMD 7.31.0 and pylint 3.3.9
The example, run on December 29, 2026 with jscpd 5.5.0 and Pydantic 2.11.7
The detectors: [jscpd](https://github.com/kucherenko/jscpd), [pyDoppelgangerHunt](https://github.com/jonathanschaab/pyDoppelgangerHunt), [Clone Digger](https://github.com/mathbeal/clonedigger-revival), [PyChase](https://github.com/Rudra644/PyChase) and [PMD CPD](https://docs.pmd-code.org/latest/pmd_userdocs_cpd.html)
Finding renamed copies: B. S. Baker, [On finding duplication and near-duplication in large software systems](https://doi.org/10.1109/WCRE.1995.514697), WCRE 1995
The four types: C. K. Roy, J. R. Cordy and R. Koschke, [Comparison and evaluation of code clone detection techniques and tools](https://doi.org/10.1016/j.scico.2009.02.007), Science of Computer Programming, 2009
When copies help: C. J. Kapser and M. W. Godfrey, ["Cloning considered harmful" considered harmful](https://doi.org/10.1007/s10664-008-9076-6), Empirical Software Engineering, 2008
When copies hurt: E. Juergens and others, [Do code clones matter?](https://arxiv.org/abs/1701.05472), ICSE 2009
When a merge is safe: N. Tsantalis, D. Mazinanian and G. P. Krishnan, [Assessing the refactorability of software clones](https://doi.org/10.1109/TSE.2015.2448531), IEEE TSE, 2015
Refactoring tools: M. Mondal, C. K. Roy and K. A. Schneider, [A survey on clone refactoring and tracking](https://clones.usask.ca/pubfiles/articles/Mondal_SurveyCloneRefactoringJSS2019.pdf), Journal of Systems and Software, 2020
{% endcall %}

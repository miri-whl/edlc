---
title: Write a rule that holds
description: Lessons on writing a new check: when a review finding should become one, how to test it against the checker it replaces, and what to do about a false alarm.
---

# Write a rule that holds

These lessons are about the rule itself: when to write one, how to test it and how to fix it.

## A finding seen twice becomes a check

Review findings repeat when the standard lives only in a document or a skill. The release proposal turned this into a principle: fix a finding the first time, and write the check that stops a third the second time. miri-py's check-id audit exists because two check ids matched nothing for as long as they existed, and its local house rule `outcome-status-compare` exists because the same comparison kept coming back after the type sweep removed it.

## Compare a new rule with the checker it replaces

Pattern rules can be wrong without anyone noticing. In a trial that rewrote five existing checkers as ast-grep rules, two of the drafts were faulty: one raised 3 false alarms and one missed 509 cases. Running each draft beside the checker it replaced exposed both. For the other checks, the counts matched line for line.

## Fix a false alarm in the rule

The house rule `record-spill` flags a call that passes two fields of one record as separate arguments. wayfinder reported a false alarm on `make_archive(..., root_dir=out.parent, base_dir=out.name)`. The two values are parts of a path, and the function needs them apart.

An ignore comment would have silenced that one line and left the same alarm waiting in every other repository. house-rules 0.2.0 changed the rule: it now skips a pair when both fields are path parts. We ran the old and the new rule on the same two calls. The old one flagged the archive call and a real spill, `Person(p.name, p.age)`. The new one flags only `Person`.

**The lesson:** correct the rule, and add the false alarm to its tests as code it must leave alone. Then check that the rule still finds a real case. Keep ignore comments for a line that breaks the rule on purpose.

{% call sources() %}
An internal release coordination proposal, dated December 22, 2026
An internal proposal for ast-grep house rules, dated December 23, 2026
miri-py: `docs/project/house-rules/explained.md`, sections 2 and 5 (at commit `58d07bd`)
`house-rules/CHANGELOG.md` (0.1.2 and 0.2.0), `house-rules/src/house_rules/rules/record-spill.yml` at tags `house-rules-v0.1.2` and `house-rules-v0.2.0`, both run on December 26, 2026
{% endcall %}

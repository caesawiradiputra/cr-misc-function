---
type: Template Cell
title: Scenario Test & Capture
description: The Test Scenario and PIC columns of the Scenario Test table; scenarios are inferred from the release folder.
tags: [bast, template, engineer-owned]
generated:
  by: claude-code/sonnet-5.5
  at: 2026-10-12T23:22:08+07:00
status: draft
---

Fill the "Test Scenario" and "PIC" columns with inferred scenarios; PIC is the user (`atlassianUserInfo`). Infer from the release folder and use the terms of this ticket's own pipeline: a change to an S1 variable gets a row that runs the batch and checks that variable in the S1 input and the rule result, a schema change gets a row that verifies the schema. Never reuse a scenario name from another team's flow (a name such as "Generate Payload to S1" belongs to one specific flow).

Leave Capture Screen empty (the engineer adds it by hand). If nothing can be inferred, leave the section empty rather than inventing scenarios.

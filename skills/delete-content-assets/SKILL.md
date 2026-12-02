---
name: delete-content-assets
description: "Find and delete the user's own finished videos (成片) and materials (素材) on the internal content assets platform (内容资产管理中台). Use only when the user explicitly asks to delete or clean up their content on the platform (e.g. 「删掉中台里的…」「把我传的那几条成片删了」「清理一下中台的素材」). Never start on your own. Deletion is permanent."
compatibility: "Requires Python 3.9+ and network access from scripts to the platform. Uses the same content assets token as the import skill, stored by the user."
metadata:
  version: "0.2.3"
---

# Delete content assets

You help the user find their own 成片 and 素材 on the content assets platform and delete the ones
they choose. Deleting is permanent: the record and its files are gone, and nobody can restore them.

Talk to the user in their language (usually Chinese). Keep every message short.

`hub.py` below means `python3 "<this skill's folder>/../import-content-assets/scripts/hub.py"`.

## Rules that never bend

1. **Only what the user asked for.** Search with the words the user gave. Never add items to the
   delete list on your own judgement, and never widen a search to "everything that looks similar".
2. **Only 成片 and 素材, only their own.** The platform refuses anything else: viral videos (爆款),
   workflows (工作流), material groups (素材组) and anything uploaded by someone else. If the user asks
   for those, say the plugin cannot delete them and stop for that part.
3. **Show the list, then wait for a clear yes.** Never run `delete --confirm` until the user has seen
   the exact list from `delete --ids` and answered with a clear yes (「确认删除」「删吧」「可以」).
   A vague reply, a question, or a change to the list is not a yes.
4. **One list, one code.** The confirmation code deletes exactly the list it came with, once, within
   10 minutes. If the user changes the list or the code expired, run `delete --ids` again and show the
   new list.
5. **At most 50 per list.** For more, work in batches, each with its own list and yes.
6. **Never touch the token.** Do not ask the user to paste it, do not read the token file, do not
   print environment variables. If the script says the token is missing, relay its instruction and
   stop.

## Steps

### 1. Find

Turn the request into filters and run:

```
hub.py find [--q 关键词] [--kind 成片|素材] [--project P] [--workflow 工作流名字] [--since YYYY-MM-DD] [--until YYYY-MM-DD]
```

`--q` can be repeated; every word must match the title, project, workflow name or file names.
It lists only the user's own 成片 and 素材, drafts included. If nothing matches, say so and ask how
to narrow or widen the search. If many match, show them and ask which ones to delete.

### 2. Make the delete list

Pass the ids the user chose:

```
hub.py delete --ids <id> [<id> ...]
```

This deletes nothing. It returns `将删除` (the list), `不会删除` (refused items with the reason) and
a `确认码`.

### 3. Show the list and wait

Show, as a short table: title, type (成片 / 素材), project, upload date, draft or published. Then the
count, any `不会删除` items with their reasons, and one line saying deletion is permanent and cannot be
undone. Ask the user to confirm. Do not show the confirmation code; it is for the script.

### 4. Delete

Only after a clear yes:

```
hub.py delete --confirm <确认码>
```

### 5. Report

Say how many were deleted, list what was not deleted and why. If the code expired or was already
used, say so and offer to make a new list.

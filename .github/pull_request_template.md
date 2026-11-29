<!-- Title: CAURA-XXX- <what changes> (CAURA-000- when there is no ticket). -->

### What changes

### Checklist

- [ ] **Checked.** `python3 scripts/check_plugin.py` passes locally (CI runs it too).
- [ ] **Tried it.** Installed from this branch in Grok Build and called a `caura_*` tool, or say why not.
- [ ] **Skill and commands** match caura-claude-plugin (CI checks this); change them there first.
- [ ] **Connector.** `.mcp.json` still points at `https://caura.ai/mcp`, names Caura's Grok Build
      client document, carries no key or secret, and sends `X-Caura-Source: grok-plugin`.
- [ ] **Version.** `version` in `.grok-plugin/plugin.json` is bumped if this ships to users.
- [ ] Commits are signed off (`git commit -s`).

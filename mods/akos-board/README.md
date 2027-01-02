# AKOS board for Claude Code

Shows the AKOS library above the prompt, one square per pack. It starts with every square
coloured. Once Claude reads a pack, only the packs read in that conversation stay lit, with the
count and their names. **Hide** removes it from the conversation.

It draws in the VS Code panel and the desktop app; in the terminal it is one line of squares.
It needs a Claude Code version that runs hooks modules (tested on 2.1.358) and changes nothing
about how Claude works: it only looks at which pack files were read.

```text
/plugin marketplace add ipaud/AKOS
/plugin install akos-board@akos
```

From a checkout, link it instead, then start a new conversation:

```bash
ln -s ~/DEV/AKOS/mods/akos-board ~/.claude/skills/akos-board
```

Test it with `claude plugin test mods/akos-board`.

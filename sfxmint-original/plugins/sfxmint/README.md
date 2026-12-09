# SFXMint for Claude Code

Free CC0 sound effects for apps and games, found and downloaded from Claude Code: ask by event (`button-click`, `coin`, `error`), take a whole set (UI, platformer, RPG), or search by description with duration, loop and format requirements. Library sounds are CC0, no attribution, as WAV or MP3.

Install:

```
/plugin install sfxmint --marketplace sfxmint/sfxmint-mcp
```

This plugin adds the SFXMint MCP server (`https://sfxmint.com/mcp`, Streamable HTTP) and the `sfxmint` skill.

## API key (optional)

Search works without a key. Downloads take a free account's API key: make one at https://sfxmint.com/key (no card), then paste it into the plugin's **SFXMint API key** setting when Claude Code asks. It is stored in Claude Code's secure storage and sent only to sfxmint.com. A free key gives 3 different sound downloads a day, the website and the API together; download credits go past that.

When the library has no fitting sound, Claude can ask whether to have one made with paid credits (`generate_sound`); it never pays for you. Made sounds are not CC0: use them in your own projects, don't redistribute them as files.

## Links

- Docs: https://sfxmint.com/api/docs
- Privacy: https://sfxmint.com/privacy · Terms: https://sfxmint.com/terms
- Issues: https://github.com/sfxmint/sfxmint-mcp/issues

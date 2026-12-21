# token-weather

A live forecast of your context window, drawn in the band above the prompt and refreshed after every turn:

```
☂ Showers  67%  134.4k / 200k  ▂▃▄▅▆  ▲ +98.3k last turn
```

| Used | Forecast | Colour |
| --- | --- | --- |
| under 25% | ☀ Clear | yellow |
| 25–49% | ☁ Cloudy | cyan |
| 50–74% | ☂ Showers | blue |
| 75–89% | ☇ Storm | magenta |
| 90% and up | ↯ Compact soon | red |

After the forecast come the percent used, the tokens used out of the window, a chart of the last 12 turns (each bar is how full the window was after that turn), and how much the last turn added. The first reading has nothing to compare against, so it reads as sunrise: `sunrise · 36.1k at start`. After a compaction the change reads as a drop (`▼ -160k last turn`).

## Auto-sync at 325k tokens (off)

Auto-sync is off: the mod never runs `/agentic-sessions:sync`. To turn it back on, set `AUTO_SYNC` to `true` in `hooks/register.tsx`.

When it is on and the main conversation's context reaches **325k tokens**, the mod runs `/agentic-sessions:sync` for you, so a long session is recorded in the agentic-sessions bundle before a compaction can lose its detail. A toast says it started. It runs once; if a compaction brings the context back under 325k, it runs again the next time the context crosses the line. Subagents' turns never start it.

This needs a plugin that provides `/agentic-sessions:sync` (the `agentic-sessions` plugin) installed from any marketplace. Without it the run is refused, a toast says so, and the mod tries again after the next turn.

Built against Claude Code 2.1.331.

## Installation

```
/plugin install token-weather@agent-toolkit
/reload-plugins
```

The band appears once the first turn of a session finishes.

## Capabilities

It reads the session's context usage and keeps its own history and a `synced` flag in session state. With auto-sync on, at 325k tokens it runs one slash command, `/agentic-sessions:sync`, through `$.command.run`, and shows a toast. That skill commits and pushes to the agentic-sessions bundle under its own rules. The module itself calls none of `$.process`, `$.fs`, `$.http` or `$.env`.

## How it works

This is a working reference for this repo's [mod rules](../../.claude/rules/mods.md). For how mods work in general, read [Getting started with Claude Code mods](https://claude.dev/blog/getting-started-with-claude-code-mods/).

```
plugins/token-weather/
  .claude-plugin/plugin.json   — manifest; "types" points at the state contract
  hooks/hooks.json             — { "modules": ["./register.tsx"] }
  hooks/register.tsx           — the hooks module
  types/index.d.ts             — PluginState contract for the history in $.state
  tests/forecast.test.ts       — unit tests for the pure formatting functions
  tests/band.test.tsx          — engine tests: raises turn.complete, mounts the band
  tests/sync.test.ts           — engine tests: no auto-sync at 325k while it is off
  tsconfig.json                — extends the types Claude Code writes on load
```

The module registers two hooks:

- **`turn.complete`** reads `$.session.usage()` and appends `{ tokens, window }` to a 12-reading history kept in `$.state`, so it survives hot reloads. With `AUTO_SYNC` on, on a main-thread turn that reaches 325k with `synced` unset, it sets `synced` and schedules `$.command.run({ command: 'agentic-sessions:sync' })` on a zero-delay `$.clock.after`, since a command can't start inside a hook the turn waits on. A reading back under 325k clears `synced`.
- **`ui.render` on `AbovePrompt`** reads the history and draws the line from `$.ui.resolve(e)`'s `Box` and `Text`. It draws its line above `next(e)`, so the bands of other mods still show beneath it, and returns `next(e)` alone when there is no history yet or a survey holds the band.

## Tests

```
claude plugin test plugins/token-weather
```

`tests/band.test.tsx` answers `session.usage` with fixed readings, raises `turn.complete` through the engine, then mounts `AbovePrompt` on the terminal and desktop surfaces and checks the drawn line. It also covers the survey and zero-window cases, and that another mod's band still draws beneath the line. `tests/sync.test.ts` raises turns across 325k and checks `/agentic-sessions:sync` never runs while auto-sync is off, and never runs for a subagent. `tests/forecast.test.ts` covers the weather bands, number formatting, the sunrise reading and the drop after a compaction.

To type-check on a machine where Claude Code has loaded the mod: `npx tsc -p plugins/token-weather`.

# johanviberg-plugins

Plugins for agentic development with Claude Code: agents, skills, and the tooling around them.

[![subcontract in a synthetic session](docs/subcontract/demo.gif)](plugins/subcontract)

## Plugins

| Plugin | What it does |
| --- | --- |
| [subcontract](plugins/subcontract) | Keeps your main model for planning and judgment, and subcontracts test runs, searches, routine code, and review to subagents on cheaper models |

## Install

Add the marketplace once:

```
claude plugin marketplace add johanviberg/johanviberg-plugins
```

Then install the plugins you want, in each project where you want them:

```
claude plugin install subcontract@johanviberg-plugins --scope project
```

Inside Claude Code, `/plugin marketplace add johanviberg/johanviberg-plugins` and then `/plugin` do the same through a menu. Each plugin's README says how to set it up.

## Layout

```
.claude-plugin/marketplace.json   lists every plugin
plugins/<name>/                   one plugin each, with its own
  .claude-plugin/plugin.json      name, version, and options
  agents/  skills/  ...
  README.md
docs/<name>/                      images and recordings, kept out of the plugin so installs stay small
scripts/check-leaks.sh            refuses home paths, emails, and private patterns
scripts/make-subcontract-demo.py  writes subcontract's demo.cast; render it with agg
```

## Adding a plugin

1. Create `plugins/<name>/` with `.claude-plugin/plugin.json`, its components, a README, and a copy of `LICENSE`.
2. Add it to `plugins` in `.claude-plugin/marketplace.json`, with `"source": "./plugins/<name>"`.
3. Run `claude plugin validate .` and `claude plugin validate plugins/<name>`.
4. Run `scripts/check-leaks.sh`.
5. Add a row to the table above.

Each plugin has its own version. Tag releases as `<name>-v<version>`, for example `subcontract-v0.1.0`.

## License

MIT. See [LICENSE](LICENSE).

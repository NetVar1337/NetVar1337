<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terminal-3d.png">
  <source type="image/webp" srcset="assets/terminal-3d.webp">
  <img src="assets/terminal-3d.png" width="900" alt="NetVar terminal boots beside a 3D ASCII dragon that turns, breathes fire, and exhales smoke. Focus: reverse engineering and AI agent infrastructure. Evidence over assumptions.">
</picture>

<p align="center">
  <a href="#workspace">Workspace</a> ·
  <a href="#upstream">Upstream</a> ·
  <a href="#contact">Contact</a> ·
  <a href="assets/terminal-3d.png">Still version</a>
</p>

I build debuggers and analysis tools for inspecting software, and sandboxes and verification systems for AI agents. I’m based in Norway and founded [Hashward](https://hashward.io/) and co-founded [BitterSecurity](https://bittersecurity.com/).

## Workspace

| Repository | What it does | Start here |
| :--- | :--- | :--- |
| [**omniwire**](https://github.com/NetVar1337/omniwire) | Coordinates AI agents and runs their tools across machines. | [Quick start](https://github.com/NetVar1337/omniwire#quick-start) |
| [**Kevlar**](https://github.com/NetVar1337/Kevlar) | Emulates x64 Windows drivers without loading them into the live kernel. | [Architecture](https://github.com/NetVar1337/Kevlar#architecture) |
| [**EchoDebug**](https://github.com/NetVar1337/EchoDebug) | Desktop workbench for debugging, disassembly, and memory inspection. | [Workbench screenshot](https://github.com/NetVar1337/EchoDebug/blob/HEAD/docs/screenshots/workbench.webp) |

**Toolbox:** `C++` · `Rust` · `TypeScript` · `Python` · `MCP` · `Unicorn`

## Upstream

- **Decepticon** — Core contributor. Hardened [credential defaults and telemetry settings](https://github.com/BitterSecurity/Decepticon/pull/802) and added [SDK contract tests](https://github.com/BitterSecurity/Decepticon/pull/1112).
- **x64dbg** — Added a [macOS cross-build to CI](https://github.com/x64dbg/x64dbg/pull/4003).
- **oh-my-pi** — Merged [MCP stdio, provider retry, and Windows terminal fixes](https://github.com/can1357/oh-my-pi/pulls?q=is%3Apr+author%3ANetVar1337+is%3Amerged).
- **Serena** — Fixed [`rust-analyzer` detection from `PATH`](https://github.com/oraios/serena/pull/1173).
- **Claude Code Action** — Fixed [shell-comment parsing in `claude_args`](https://github.com/anthropics/claude-code-action/pull/1055).

## Contact

[Hashward](https://hashward.io/) · [Security consulting](https://bittersecurity.com/) · [X](https://x.com/NetVar1337)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terminal-footer.png">
  <img src="assets/terminal-footer.gif" width="900" alt="">
</picture>

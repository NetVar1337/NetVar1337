<picture>
  <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="./assets/fjord-mobile.png">
  <source media="(max-width: 600px)" type="image/webp" srcset="./assets/fjord-mobile.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/fjord.png">
  <source type="image/webp" srcset="./assets/fjord.webp">
  <img src="./assets/fjord.png" width="100%" alt="NetVar1337 · M.H., Norway. A lantern glows in a watchtower above a moonlit ASCII fjord.">
</picture>

<p align="center">
  <a href="#workspace">Workspace</a> ·
  <a href="#upstream">Upstream</a> ·
  <a href="#contact">Contact</a> ·
  <a href="./assets/fjord.png">Still&nbsp;image</a>
</p>

I’m **M.H.**, a reverse engineer in Norway. I build debuggers to see what software does at runtime, and sandboxes to run AI agents and verify their work. I founded [Hashward](https://hashward.io/) and co-founded [BitterSecurity](https://bittersecurity.com/).

## Workspace

<table>
  <tr>
    <td width="24%" align="center"><img src="./assets/omniwire-mesh.png" width="180" alt=""></td>
    <td><strong><a href="https://github.com/NetVar1337/omniwire">omniwire</a></strong><br>
    Coordinates AI agents and runs their tools across machines.<br>
    <a href="https://github.com/NetVar1337/omniwire#quick-start">Quick start →</a></td>
  </tr>
  <tr>
    <td align="center"><img src="./assets/kevlar-chip.png" width="180" alt=""></td>
    <td><strong><a href="https://github.com/NetVar1337/Kevlar">Kevlar</a></strong><br>
    Emulates x64 Windows drivers so you can inspect them outside the live kernel.<br>
    <a href="https://github.com/NetVar1337/Kevlar#architecture">Explore the architecture →</a></td>
  </tr>
  <tr>
    <td align="center"><img src="./assets/echodebug-trace.png" width="180" alt=""></td>
    <td><strong><a href="https://github.com/NetVar1337/EchoDebug">EchoDebug</a></strong><br>
    Brings disassembly, debugging, and memory inspection into one desktop workbench.<br>
    <a href="https://github.com/NetVar1337/EchoDebug/blob/HEAD/docs/screenshots/workbench.webp">See the workbench →</a></td>
  </tr>
</table>

**Toolbox** &nbsp; `C++` · `Rust` · `TypeScript` · `Python` · `MCP` · `Unicorn`

## Upstream

- **Decepticon** — As a core contributor, I hardened the [credential defaults and telemetry settings](https://github.com/BitterSecurity/Decepticon/pull/802) and added [SDK contract tests](https://github.com/BitterSecurity/Decepticon/pull/1112).
- **x64dbg** — Added a [macOS cross-build to CI](https://github.com/x64dbg/x64dbg/pull/4003).
- **oh-my-pi** — Fixed issues with [MCP stdio, provider retries, and the Windows terminal](https://github.com/can1357/oh-my-pi/pulls?q=is%3Apr+author%3ANetVar1337+is%3Amerged).
- **Serena** — Fixed [`rust-analyzer` detection on `PATH`](https://github.com/oraios/serena/pull/1173).
- **Claude Code Action** — Fixed [shell-comment parsing in `claude_args`](https://github.com/anthropics/claude-code-action/pull/1055).

## Contact

[Hashward](https://hashward.io/) &nbsp;·&nbsp; [Security consulting at BitterSecurity](https://bittersecurity.com/) &nbsp;·&nbsp; [@NetVar1337 on X](https://x.com/NetVar1337)

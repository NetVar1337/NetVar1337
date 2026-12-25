<p>
  <picture>
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="./assets/fjord-mobile.png">
    <source media="(max-width: 600px)" type="image/webp" srcset="./assets/fjord-mobile.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/fjord.png">
    <source type="image/webp" srcset="./assets/fjord.webp">
    <img src="./assets/fjord.png" width="100%" alt="NetVar1337 · Reverse engineering and agent infrastructure. A lighthouse glows beside a moonlit ASCII fjord.">
  </picture>
</p>

I’m **M.H.**, a security researcher and developer in Norway. I reverse engineer Windows internals and build infrastructure for AI agents.

I founded [Hashward](https://github.com/hashward-io), which audits smart contracts, and co-founded [BitterSecurity](https://bittersecurity.com/), where I’ve merged [300 PRs](https://github.com/BitterSecurity/Decepticon/pulls?q=is%3Apr+is%3Amerged+author%3ANetVar1337) into [Decepticon](https://github.com/BitterSecurity/Decepticon), an autonomous red-team agent.

## Tech stack

<picture>
  <source media="(max-width: 600px)" srcset="./assets/stack-mobile.svg">
  <img src="./assets/stack.svg" width="100%" alt="Languages: C++, C, Rust, Python, TypeScript, JavaScript, Go, Solidity. Reverse engineering: IDA Pro, Ghidra, Binary Ninja, x64dbg, Unicorn, Zydis, AFL++, Windows, x64 assembly, CMake. Agents and infrastructure: MCP, LangGraph, Docker, WireGuard, Linux, Node.js, SQLite, GitHub Actions.">
</picture>

## Selected projects

<table>
  <tr>
    <td width="26%" align="center"><img src="./assets/kevlar-chip.png" width="168" alt=""></td>
    <td width="74%">
      <strong><a href="https://github.com/NetVar1337/Kevlar">Kevlar</a></strong> &nbsp; <code>C++</code> <code>Unicorn</code><br>
      Emulate and trace x64 Windows drivers without loading them into the kernel. Includes coverage output for AFL++.
    </td>
  </tr>
  <tr>
    <td align="center"><img src="./assets/omniwire-mesh.png" width="168" alt=""></td>
    <td>
      <strong><a href="https://github.com/NetVar1337/omniwire">OmniWire</a></strong> &nbsp; <code>TypeScript</code> <code>MCP</code><br>
      Let AI agents manage servers over a WireGuard mesh, with 88 MCP tools and automatic SSH failover.
    </td>
  </tr>
  <tr>
    <td align="center"><img src="./assets/firefox-sidebar.svg" width="168" alt=""></td>
    <td>
      <strong><a href="https://github.com/NetVar1337/claude-for-firefox">Claude for Firefox</a></strong> &nbsp; <code>JavaScript</code><br>
      A community port with sidebar chat and Claude Code integration.
    </td>
  </tr>
</table>

## Open source contributions

- **[Decepticon](https://github.com/BitterSecurity/Decepticon/pull/802)** — Hardened default credentials, pinned release digests, and made telemetry opt-in.
- **[x64dbg](https://github.com/x64dbg/x64dbg/pull/4003)** — Added macOS builds to CI for the debugger’s shared components.
- **[oh-my-pi](https://github.com/can1357/oh-my-pi/pull/1783)** — Fixed a Windows crash when an MCP server quit during startup.
- **[Serena](https://github.com/oraios/serena/pull/1173)** — Enabled detection of `rust-analyzer` on `PATH` without `rustup`.
- **[Claude Code Action](https://github.com/anthropics/claude-code-action/pull/1055)** — Preserved flags after comment lines in `claude_args`.

[All merged PRs →](https://github.com/search?q=author%3ANetVar1337+is%3Amerged&type=pullrequests)

## The last year

<picture>
  <source media="(max-width: 600px)" srcset="./assets/activity-mobile.svg">
  <img src="./assets/activity.svg" width="100%" alt="My weekly GitHub contributions over the last year, drawn as a mountain ridge above a fjord.">
</picture>

Open to security research and tooling work. Message me [on X](https://x.com/NetVar1337).

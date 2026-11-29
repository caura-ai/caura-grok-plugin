# Caura.AI for Grok Build

Caura gives [Grok Build](https://x.ai), xAI's coding agent, shared, governed memory for
your team. Grok recalls what your team already decided before it starts a task, follows
the rules your organization set for its agents, and saves decisions and outcomes so the
next session, or the next teammate, starts informed.

## What's included

- **Caura connector** (`https://caura.ai/mcp`): the `caura_*` tools for recall, writing
  memories, team rules, documents and the entity graph.
- **`caura-memory` skill**: tells Grok when to recall, what is worth saving, and how to
  treat recalled content.
- **Commands**: `/caura-ai:recall <topic>` and `/caura-ai:remember <text>`.

## Set up

1. Create a free account at [caura.ai](https://caura.ai).
2. Install the plugin:

   ```bash
   grok plugin install caura-ai/caura-grok-plugin --trust
   ```

3. Ask Grok "what do we know about <a project>?" or run `/caura-ai:recall`.

The first time Grok uses Caura, your browser opens caura.ai to sign in. You choose the
tenant this Grok works in and approve it; Grok gets its own agent, named after you (for
example `grok-dana`). Revoke the connection any time in caura.ai under Connect › Keys,
where it is listed as "OAuth: Grok Build". Changing your Caura password also ends it.

Grok Build signs in with a client document that caura.ai serves for it
(`oauth.clientId` in `.mcp.json`); it allows redirects only to your own machine. No key
or secret is stored in the plugin.

## Data

The plugin sends data only to your Caura account at `caura.ai` (the one network
endpoint it uses is `https://caura.ai/mcp`):

- the search queries Grok makes when it recalls memories;
- the text of memories and documents Grok saves, and the outcomes it reports;
- the sign-in token caura.ai issued for this connection, to authenticate;
- a `X-Caura-Source: grok-plugin` header, so Caura can count connections made
  through this plugin. It carries nothing about you.

Caura stores saved memories in your organization's account, under your
organization's access rules, until you delete them. The plugin itself stores
nothing, runs no local programs and installs no hooks. See the
[privacy policy](https://caura.ai/legal/privacy/) and [terms](https://caura.ai/legal/terms/).

## Support

Open an issue in this repository, or see the [docs](https://caura.ai/docs/integrations/grok).

## License

Apache-2.0

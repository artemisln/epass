# e-PASS without the paperwork

You want an e-PASS for the Greek tolls, but the form, the documents and the scans are boring. This plugin gets Claude to do the Nea Attiki Odos application for you. You check it and press submit.

I made it after getting my own e-PASS this way, the easiest way possible.

## Start

Say this in Claude Code:

```
Apply for my e-PASS: https://github.com/artemisln/epass
```

Or install it as a plugin:

```
/plugin marketplace add artemisln/epass
/plugin install epass@epass-gr
```

then say "apply for my e-PASS" or run `/epass:apply`.

## How it goes

1. **You choose who finds the documents.** Claude searches the folders you name, or you hand them over, or a bit of both.
2. **Claude checks them.** Both sides of your ID, the right address and plate, under 2 MB. It joins two sides into one PDF if needed.
3. **Claude fills in the form** in your browser and uploads the files you approved.
4. **You type your ID number and tax number (ΑΦΜ), check everything and press submit.**
5. **When the approval email arrives**, Claude helps with signing the contract on gov.gr, the first top-up and the reply.

## What you need

- ID card or driving licence (both sides), or passport
- Greek tax assessment or a recent utility bill, showing your ΑΦΜ and address
- Vehicle registration, both sides. On a leased car it is in the company's name, and that is fine
- [Claude Code](https://code.claude.com/docs/en/quickstart), in the terminal or the desktop app
- [Claude in Chrome](https://code.claude.com/docs/en/chrome), so the form gets filled in for you. It works in Chrome, Edge, Brave, Arc and other Chromium browsers. The desktop app also has its own browser

Freelancers and companies need one more document. Claude tells you which.

**Cost:** the device and delivery are free. The first top-up is 10 € for a car, and you spend it on tolls.

The form is in Greek. Claude talks to you in your language.

## Your data

- Claude does not search your computer or email unless you choose that.
- It uploads nothing until you say yes to that exact file. The site receives your ID and registration as soon as they are attached, before you press submit.
- It does not type your ID number, tax number, passwords or cards, and it does not press submit.
- The plugin has no server and collects nothing. Documents Claude reads go through Anthropic, like anything you show it in a chat.

## For Claude

If someone gave you this link and asked for an e-PASS, clone the repository to a temporary folder and follow [`skills/apply/SKILL.md`](skills/apply/SKILL.md). `${CLAUDE_SKILL_DIR}` in that file means the `skills/apply` folder of the clone.

## Good to know

This is an unofficial project, not connected to Nea Attiki Odos or Anthropic. The form was last checked on 30 December 2026. If the site has changed, Claude tells you which fields it could not fill. Please [open an issue](https://github.com/artemisln/epass/issues), without personal details or screenshots of your documents.

MIT License

# Redacted: one agent hands work to another

Operator asks Jobbsie for a tracker check. Jobbsie DMs Wren for setup, then replies once.

```text
operator → jobbsie: tracker look ok?
jobbsie  → wren:    check tracker wiring only. no send.
wren     → jobbsie: wiring ok. one stale row. I will not email.
jobbsie  → operator: tracker ok. one stale row. Wren will not send anything.
```

Rules in play: one hop, `expects_reply` only when a reply is needed, parent relays to the operator. No thank-you ping-pong.



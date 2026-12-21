# Laura direct SIP chat

The optional RustPBX route accepts authenticated local SIP MESSAGE requests
addressed to extension 1002. It accepts UTF-8 plain text and text in CPIM
envelopes. The authenticated sender determines the reply address.

Run the reply service on the same host or in the same loopback network
namespace as RustPBX. It uses the voice-agent Python environment and reads
`MISTRAL_API_KEY`, `AGENT_NAME` and `LLM_MODEL` from the process environment.
It listens only on `127.0.0.1:19092`.

Enable the route with `RUSTPBX_LAURA_CHAT=1` in RustPBX's process environment.
The sender must be a registered local SIP user with a numeric extension and
must authenticate the SIP MESSAGE request. Start by sending a short text to
1002 from a Linphone test account.

The service generates one reply per message and does not keep text history.
Voice tools are unavailable in text chat. Group rooms need a group-capable
Linphone participant for 1002 and separate Flexisip room routing; this direct
message handler does not join or reply to rooms.

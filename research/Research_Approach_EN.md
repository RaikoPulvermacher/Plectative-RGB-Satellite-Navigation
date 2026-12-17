# Research approach – plectative satellite navigation
**Destiny Rai-Ko Pulvermacher** · 17 December 2026 · [PORL v1.0](../LICENSE)

## Question
What navigation information can be obtained from local marker relations, frequency histories, spectral characteristics and plectative RGB source provenance without supplying a global clock or geometric space representation to the inference core?

## Method
1. Transmitter and receiver preserve their own local records. Matching event identifiers link records without asserting physical simultaneity.
2. Received frequency, spectral level and local marker intervals are compared with the transmitted record. In v0.2.0 the receiver is its own local origin (0,0,0).
3. Plectative multiplication cyclically encodes/decodes source terms (B=+, G=▼, R=ω); preserving addition retains individual channel terms.
4. Relative source motion is not automatically equivalent to the receiver's own motion. Source changes are explicit.
5. A passive reception confirmation is distinguished from active return-channel acknowledgement; standard GPS broadcasts are one-way.

## Test stages
v0.1.0 generates synthetic observations with simplified geometry, prescribed kinematic orbits and a first-order Doppler model. Its inference core receives neither world coordinates nor a global time. v0.2.0 eliminates geometric generation entirely and uses predefined symbolic patterns instead. Both are information-processing tests, not validation of physical GPS behaviour.

Claims about metric velocity, altitude, absolute position and nanometre precision require real observations and an independent physical reference. The local origin alone does not provide that reference. The tested plectative accumulation has not demonstrated an accuracy advantage over simple counting. Negative results are preserved.

## Next experiment
Collect actual locally timed satellite signal measurements, event markers or timestamps, frequency/phase and spectral characteristics; use independently measured vehicle speed and altitude only as validation targets. Compare against established Doppler/STAN baselines; test clock drift, atmospheric effects, multipath and correlated errors. The new inference core would not be supplied with a shared global clock.

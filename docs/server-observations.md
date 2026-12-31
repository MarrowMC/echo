# What a Marrow server hook can establish

**Live credit stays disabled.** Marrow 0.3.7 reported a powered lamp, but it also reported the last positive value when vanilla no longer considered the position loaded. A reading without a trustworthy time and availability cannot prove 100 consecutive ticks.

## Reproduce

Build and validate the current probe with the [pinned source checkout](../README.md#versions-and-upgrades). Omit `--prepare` only with a compatible live driver, a provisioned game and a disposable test world.

```sh
blood run echo_verify.main -- station --prepare --out dist/station-test
```

The [station driver](../tools/echo_verify/src/cli/verify.blood) builds the probe and runs its SDK controls. `--prepare` validates the scenario without starting Minecraft. Live mode pairs each numbered SDK sample with the matching vanilla checks before and after it. The expected sequence is unavailable, zero, positive, unavailable, positive, positive, zero. The [diagnostic](../examples/station/src/report.blood) labels contradictory fields inconsistent and never treats a block number or chunk event as proof of power.

Check `vanilla-checks.txt` for the ordered server markers and `results/report.json` for the individual SDK comparisons. When the driver exits nonzero but produced a server log, the verifier keeps the markers before propagating the failure. A missing or reordered control invalidates the comparison. Render-thread chat is ignored. No full game log is copied.

## Marrow 0.3.26 recheck

Minecraft 26.4.1, Blood 0.0.28, Linux ARM64, [pinned host](https://github.com/MarrowMC/marrow/tree/62cfe63cf2b5819fadf034c956edc7299b90c1a7). The integrated server reproduced the stale positive: **110 of 111** checks passed. All 14 vanilla markers arrived in order. At request 4, both vanilla checks reported the station unloaded, but the SDK still reported positive. This fails the prerequisite for granting credit. The wire probe and `redstone_signal` describe emitted power, not the lamp’s received power. Substituting either would change the rule.

## Marrow 0.3.7 baseline

Minecraft 26.4.1, [Marrow 0.3.7](https://github.com/MarrowMC/marrow/tree/fba2848a94b8a32784a39b9974ced362a9e5dcd9), Blood 0.0.22, JDK 25, Linux ARM64, integrated server. **110 of 111** checks passed. All 14 vanilla markers arrived in order. At request 4, the only mismatch, vanilla reported the position was no longer loaded but the SDK still returned loaded, block 11626 and power 15. The live verifier exits nonzero, as it should.

- [Server hooks now read a server counter](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/runtime/layers.blood#L390-L397), not the client frame index. The probe did not see a skipped callback in this run. A clock does not date the cached value.
- The [Java adapter](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/host/src/mc264/java/com/marrow/mc264/Mc264Adapter.java#L11694-L11714) skips absent levels or chunks and publishes changed levels. The [runtime](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/runtime/world.blood#L1004-L1028) can return an old byte or zero. Watch eviction is not an availability notification. The SDK also offers [world identity](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/sdk/services_v2.blood#L2411), which is not proof of signal freshness.

A clean reading should carry availability and acquisition tick together. Until then, the probe stays diagnostic only. Do not replace the expected unavailable value with a positive one just to make the test pass.

## Earlier 0.3.6 comparison

Minecraft 26.4.1, [Marrow 0.3.6](https://github.com/MarrowMC/marrow/tree/354b1bc4837372c769683f451bfa714133f5add8), Blood 0.0.22, JDK 25, Linux ARM64, integrated server. The updated live check passed **110 of 111** steps. All 14 vanilla markers matched. Only the fourth request disagreed: **expected unavailable, got positive**. Four simulator tests passed independently, including checks for contradictory samples. Neither result proves a continuous server clock.

The previous scenario passed 104 of 111 checks. Six assertions expected the earlier host’s empty mirror; one expected an unload event. Those assumptions made a good reading look like a failure.

To check vanilla independently, we repeated the same pack and scenario with a retained game directory, then repeated it with the wait after `tick sprint 1200t` increased from 100 to 4,000 frames. Both runs still failed the same seven assertions. In **each** run, all 14 expected markers appeared in order on the server thread. These bracket the seven requests below. Block numbers are observations for this build, not IDs to hardcode.

| Request | Vanilla check before and after | Last event | SDK loaded | Block | Signal byte |
| --- | --- | --- | --- | ---: | ---: |
| 1 | Not loaded | None | No | 0 | 0 |
| 2 | Lamp off | Load | Yes | 11627 | 0 |
| 3 | Lamp on | Load | Yes | 11626 | 15 |
| 4 | Not loaded after removing force-load | Load | Yes | 11626 | 15 |
| 5 | Loaded again, lamp on | Load | Yes | 11626 | 15 |
| 6 | Player nearby, lamp on | Load | Yes | 11626 | 15 |
| 7 | Player nearby, lamp off | Load | Yes | 11627 | 0 |

Request 4 shows why a positive reading is not enough. Vanilla’s `unless loaded` succeeded on both sides of the read. The SDK still said loaded and returned 15. Those checks need not use identical definitions of loadedness. Neither a longer wait nor the last chunk event establishes freshness.

- The [host watch](https://github.com/MarrowMC/marrow/blob/354b1bc4837372c769683f451bfa714133f5add8/host/src/mc264/java/com/marrow/mc264/Mc264Adapter.java#L8768-L8788) skips absent chunks and publishes changed signal levels. It does not send an absence in that branch. The [runtime](https://github.com/MarrowMC/marrow/blob/354b1bc4837372c769683f451bfa714133f5add8/packages/runtime/world.blood#L1010-L1022) returns a stored byte or zero, not a timestamped sample.
- The probe saw a non-unit change between callbacks. [Core.tick](https://github.com/MarrowMC/marrow/blob/354b1bc4837372c769683f451bfa714133f5add8/packages/runtime/loader.blood#L3682-L3685) reads the frame counter. Neither it nor the callback count proves continuous server time.

The [probe](../examples/station/src/source.blood) explicitly disables credit. Its “unsupported” label is a safety decision, not an independent check. The post-power check requires an unavailable reading. A retained 15 is not success. This experiment says nothing about dedicated servers.

## Historical observations

Minecraft 26.1.2, JDK 25, Linux ARM64 and Blood 0.0.19. The mismatch was observed with [Marrow 63d0096](https://github.com/MarrowMC/marrow/tree/63d009622fa0832c53bb634bf18d8c620ac2dc68) and [8785430](https://github.com/MarrowMC/marrow/tree/878543009f75bec9fffcde638245b9ca04215293). These revisions are not current runtime pins.

The driver builds a vanilla lamp at Overworld **520 80 520**, chunk **32 32**, with the power source at **521 80 520**. Only the test driver issues commands. The [Blood mod](../examples/station/marrow.blood) has world-read, asset and HUD capabilities, not administrator or world-write access. A config change carries only a request number. The next [server tick](../examples/station/src/hooks.blood) reads the SDK fields. The integrated client's HUD displays the resulting diagnostic report; it never supplies a measurement.

For each request the driver uses vanilla commands to check the condition before and after the probe. Only the matching **server thread** markers count, in order. A client chat echo, successful command submission or screenshot is not proof of the condition. The final two phases additionally require a player standing on the viewing platform.

| Request | Vanilla checks bracketing the request | Last matching chunk event |
| --- | --- | --- |
| 1 | Station not loaded | None observed |
| 2 | Loaded, lamp unlit, air beside it | Load |
| 3 | Loaded, lamp lit, redstone block beside it | Load |
| 4 | Force-load removed, station confirmed unloaded | Unload |
| 5 | Loaded again, lamp lit, source present | Load |
| 6 | Player nearby, lamp lit, source present | Load |
| 7 | Player nearby, lamp unlit, source removed | Load |

All seven requests returned **loaded=false, block=0, override=0** at the same position. The server hook also observed a non-unit change in `Core.tick()` between consecutive delivered callbacks. The 111 game steps and assertions and 14 vanilla markers reproduce this observation. The lamp conditions establish lit/unlit behavior, **not** an exact numeric power measurement. The last chunk event is a historical fact, not proof of continuing residency.

On that earlier host the live mirror never returned a positive value. The driver also runs [three independent SDK tests](../examples/station/tests/source_tests.blood). Marrow’s simulator injects nonzero values and checks the block coordinates, signed chunk math, an adjacent chunk, another dimension and propagation to the diagnostic display. Replacing the reads with constants in a scratch copy failed both measurement tests. These controls exercise the reader, not vanilla simulation or a live provider.

## Why the readings collapse

The following source links explain the older Minecraft 26.1.2 experiment only. See the [0.3.7 baseline](#marrow-037-baseline) for the changed signal behavior.

- [World adapter](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/world.blood#L628-L636): live `redstone_get` reads an override and defaults to zero when absent. The [SDK proxy](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/sdk/bmod_layers.blood#L2224-L2232) can also return zero if the service is unavailable. No presence information crosses this interface.
- [World mirror](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/world_live.blood#L353-L379): missing sections read as air. Any loaded section can make a column appear present. [MinecraftAdapter26](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/host/src/main/java/com/marrow/hostcore/MinecraftAdapter26.java#L4159-L4205) gates section ingestion on client terrain drawing while separately dispatching server chunk events. A checked chunk coordinate alone cannot certify a sample at a particular Y.
- [Host clock](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/host/src/main/java/com/marrow/hostcore/HostCoreRuntime.java#L3645-L3655): the host writes a distinct server tick. [SDK dispatch](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/loader.blood#L2393-L2396) instead uses [the frame counter](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/layers.blood#L137-L141), [copied from the frame index](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/lib.blood#L2978-L2988). Counting delivered callbacks cannot establish that none were missed.

The adapter therefore marks the source unsupported at activation. The raw values are diagnostic only. This is an explicit policy for the probe, not automatic capability detection. Neither a nonzero override nor a config request can grant progress. No conclusion about a dedicated server or another loader revision follows from this run.

## Smallest host contract that would change the decision

A general, read-only server query should return **one coherent result** for a world activation, dimension and position, sampled on the server tick:

- A known incoming signal in 0–15, including an explicitly present zero, with its server tick and defined sampling phase.
- A temporary absence, such as an unloaded position, with the tick. Do not load the chunk to answer the query.
- An unsupported or denied source, never represented by an ordinary value. A transport failure is not a sample.

Bind the source to a server-owned activation. Replace the [session](library.md#replace-a-catalog-safely) on world or clock change. Only then map known readings to `Measured`, temporary gaps to `Unavailable` and a lost capability to `Unsupported`. The library cannot authenticate a number supplied by another caller.

Before enabling credit, repeat the vanilla controls with the new adapter and require positive, zero and unavailable results in their respective phases. Verify 99 qualifying ticks do not complete, tick 100 does, and an unload or activation change at tick 99 prevents completion on the next sample. The [library controls](../tests/reader/rules/observation_tests.blood) demonstrate this policy with controlled data; real redstone-driven completion remains unverified.

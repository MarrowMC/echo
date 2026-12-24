# What a Marrow server hook can establish

**Live credit stays disabled.** The [current target](../README.md#versions-and-upgrades) can return [zero when the redstone mirror lacks a reading](https://github.com/MarrowMC/marrow/blob/354b1bc4837372c769683f451bfa714133f5add8/packages/runtime/world.blood#L1010-L1022) and [uses the frame clock for `Core.tick`](https://github.com/MarrowMC/marrow/blob/354b1bc4837372c769683f451bfa714133f5add8/packages/runtime/loader.blood#L3682-L3685). The measurements below are from an earlier host. They do not establish current vanilla server behavior.

## Reproduce

Build and validate the current probe with the [pinned source checkout](../README.md#versions-and-upgrades). Omit `--prepare` only with a compatible live driver, a provisioned game and a disposable test world.

```sh
python3 scripts/verify_station.py --prepare --out dist/station-test
```

The [driver](../scripts/verify_station.py) builds the probe and runs its SDK controls. `--prepare` validates the scenario without starting the game. Only a full live run also writes screenshots and ordered vanilla markers. Investigate nonzero exits: a changed observation can indicate an improved adapter.

## Historical observations

Minecraft 26.1.2, JDK 25, Linux ARM64 and Blood 0.0.19. The mismatch was observed with [Marrow 63d0096](https://github.com/MarrowMC/marrow/tree/63d009622fa0832c53bb634bf18d8c620ac2dc68) and [8785430](https://github.com/MarrowMC/marrow/tree/878543009f75bec9fffcde638245b9ca04215293). These revisions are not current runtime pins.

The driver builds a vanilla lamp at Overworld **520 80 520**, chunk **32 32**, with the power source at **521 80 520**. Only the test driver issues commands. The [Blood mod](../examples/station/marrow.blood) has world-read, asset and HUD capabilities, not administrator or world-write access. A config change carries only a request number. The next [server tick](../examples/station/source.blood) reads the SDK fields. The integrated client's HUD displays the resulting diagnostic report; it never supplies a measurement.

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

The live mirror never returned a positive value, so the driver also runs [three independent SDK tests](../examples/station/source_tests.blood). Marrow’s simulator injects nonzero values and checks the block coordinates, signed chunk math, an adjacent chunk, another dimension and propagation to the diagnostic display. Replacing the reads with constants in a scratch copy failed both measurement tests. These controls exercise the reader, not vanilla simulation or a live provider.

## Why the readings collapse

- [World adapter](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/world.blood#L628-L636): live `redstone_get` reads an override and defaults to zero when absent. The [SDK proxy](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/sdk/bmod_layers.blood#L2224-L2232) can also return zero if the service is unavailable. No presence information crosses this interface.
- [World mirror](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/world_live.blood#L353-L379): missing sections read as air. Any loaded section can make a column appear present. [MinecraftAdapter26](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/host/src/main/java/com/marrow/hostcore/MinecraftAdapter26.java#L4159-L4205) gates section ingestion on client terrain drawing while separately dispatching server chunk events. A checked chunk coordinate alone cannot certify a sample at a particular Y.
- [Host clock](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/host/src/main/java/com/marrow/hostcore/HostCoreRuntime.java#L3645-L3655): the host writes a distinct server tick. [SDK dispatch](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/loader.blood#L2393-L2396) instead uses [the frame counter](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/layers.blood#L137-L141), [copied from the frame index](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/runtime/lib.blood#L2978-L2988). Counting delivered callbacks cannot establish that none were missed.

The adapter therefore marks the source unsupported at activation. The raw values are diagnostic only. This is an explicit policy for this SDK, not automatic capability detection. Neither a nonzero override nor a config request can grant progress. No conclusion about a dedicated server or another loader revision follows from this run.

## Smallest host contract that would change the decision

A general, read-only server query should return **one coherent result** for a world activation, dimension and position, sampled on the server tick:

- A known incoming signal in 0–15, including an explicitly present zero, with its server tick and defined sampling phase.
- A temporary absence, such as an unloaded position, with the tick. Do not load the chunk to answer the query.
- An unsupported or denied source, never represented by an ordinary value. A transport failure is not a sample.

Bind the source to a server-owned activation. Replace the [session](library.md#replace-a-catalog-safely) on world or clock change. Only then map known readings to `Measured`, temporary gaps to `Unavailable` and a lost capability to `Unsupported`. The library cannot authenticate a number supplied by another caller.

Before enabling credit, repeat the vanilla controls with the new adapter and require positive, zero and unavailable results in their respective phases. Verify 99 qualifying ticks do not complete, tick 100 does, and an unload or activation change at tick 99 prevents completion on the next sample. The [library controls](../examples/reader/observation_tests.blood) demonstrate this policy with controlled data; real redstone-driven completion remains unverified.

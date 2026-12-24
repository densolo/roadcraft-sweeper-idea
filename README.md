# Idea for RoadCraft: a road sweeper for stones and sand

![Road sweeper on the test map, with sand piles and the crew bus behind it](media/sweeper_and_bus.webp)

Example scripts for two vehicle ideas, tested in the RoadCraft Mod Editor:

1. **Road sweeper** with a front brush that clears loose stones and dumped sand.
2. **PAZ crew bus**, just for fun: a bus full of workers that can also recall other vehicles.

Video: https://www.youtube.com/watch?v=xxy2LvDKIyQ

The scripts are examples to show how the idea plays. They are not meant as finished game code.

## Why

RoadCraft is about building roads, but no vehicle cleans them. Stones and leftover sand stay on finished asphalt.
Mods can already push stones away with a brush. Clearing sand needs a script, and scripts can't be packed into a mod.
So this part needs support from the game.

## Sand sweeper

[`sand-sweeper/prop_azov_sand_sweeper.ssc`](sand-sweeper/prop_azov_sand_sweeper.ssc)

| Mode | What it does |
|---|---|
| Off | Brush up, for driving |
| Stones | Brush down, throws loose stones to the right |
| Collect sand | Takes the sand under the brush and piles part of it up on the right |
| Sweep sand | Clears the road and leaves only a small row on the right |

- The player changes modes with the dozer's own previous/next controls and icon row.
- The brush lifts by itself in reverse and comes down again when driving forward.
- The sand sound gets louder with more sand under the brush.

How it works:

- `SweepSand()` checks seven points along the brush with `GetSandHeightAt`. Where there is sand, it removes it and puts a share on the right with `SpawnSandAt`.
- The share is `collectShare` (35 %) or `sweepShare` (15 %). The rest disappears, like dust and sand picked up by a real sweeper.
- Only the loose sand layer is touched. The script never digs into the ground or the asphalt.
- `LiftInReverse()` moves only the arm. The chosen mode stays on.

Known limits:

- Sand is removed with `DbgRemoveSand`, a debug function. A proper game function would be needed.
- The mode names, hint text and icons are borrowed from the dozer or written directly in the script, in English only.
- Multiplayer was not tested.
- `testRun` and the measuring functions are only for testing.

The script expects a truck that already has these parts: a mulcher/stump grinder with a rotator named `Mulcher`, the grader controller, the action mapper, and an arm constraint named `frame_control` with the states `idle` and `enabled`.
The brush sounds are set in the truck's settings: `addon_grader_dig_sand_start` and `addon_grader_dig_sand_stop`.

## Crew bus

[`crew-bus/prop_seated_workers.ssc`](crew-bus/prop_seated_workers.ssc)

- Seats copies of the game's driver figure in rows inside a vehicle. The bus uses 14.
- It also gives a test map some Service Tokens (`recallTokens`), because test maps start with none.
- Recalling vehicles needs no script. The bus uses the same settings as the game's own Field Service Vehicle.

Seat settings used for the bus:

```
prop_seated_workers   =   {
   rows   =   5
   seatsPerRow   =   4
   seatStep   =   0.44
   aisle   =   0.56
   skipSeats   =   2
   rowStep   =   0.8
   firstRowZ   =   1.05
   seatHeight   =   1.5
   rightSingleX   =   0.66
   recallTokens   =   10
}
```

## Trying it

This works only in the Mod Editor's test game, not in an uploaded mod.

1. Copy the script files to `mods_source/ssl/azov_script_test/`. The `.resource` files expect this folder name.
2. Add the script's part to a test vehicle's generated `.cls` file, and its `.prop.resource` to the `linksDesc` list in the `.cls.resource` file.
3. In the Mod Editor's `editor.cfg`, set `UseBinarySsl: false` under `SSL: Loading:`, so it compiles scripts from source. The editor resets this at every start.
4. Start the map in Game mode.

The vehicle models are not included.

## Related mod

The released [Azov Road Sweeper](https://saber.games/games/roadcraft/mods/azov-road-sweeper) uses no scripts and clears stones only.

## About

Free fan-made project, not an official RoadCraft update. RoadCraft and its game code belong to their owners; no game files are included.
Made with help from Claude (AI).

## Use of the scripts

There is no open-source license here.

- RoadCraft, its script language and the game functions used here belong to their owners. This project claims no rights to them.
- Saber Interactive may use, change or rewrite the code written for this project in any way, free of charge and without credit.
- Everyone else is welcome to read it and learn from it.

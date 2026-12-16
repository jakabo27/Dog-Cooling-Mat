# Peltier (TEC) Dog Cooling Mat

A powered cooling bed for a dog. Thermoelectric (Peltier) modules pull heat out of a 36" x 22" x 1/8" aluminum
plate, and heatsinks, fans and a blower carry that heat out of a wooden frame underneath.

![Blitzen on the finished mat](docs/images/dog-on-mat.jpg)

![Inside of the frame: heatsinks, fans, power supplies and the control board](docs/images/build-electronics.jpg)

| Control board | Board and knob panel |
| --- | --- |
| ![Control board close-up](docs/images/control-board.jpg) | ![Control board and knob panel](docs/images/control-board-and-knobs.jpg) |

| CAD: finished mat | CAD: layout |
| --- | --- |
| ![Finished mat](docs/images/cad-finished.png) | ![Component layout](docs/images/cad-layout.png) |

## How it works

A Raspberry Pi Pico 2 W running CircuitPython drives a custom PCB:

- Two TI DRV8718-Q1 gate drivers, configured over SPI, PWM the TEC modules through external FETs.
- Two TI DRV8874 H-bridges switch the fans and the blower.
- Two ADS1115 ADCs on I2C read four thermistors.
- One rotary knob sets TEC power and another sets blower speed.
- A 4-digit 7-segment display shows the lowest plate temperature, or the knob value while you turn it.

With the TECs off, the fans keep running until the average plate temperature is 60 °F or lower.

All TEC channels are driven. Set `HALF_POWER_MODE = True` in `firmware/code.py` to power only part of them.

## The PCB

I assembled the board by hand with tweezers and a hot plate.

<table>
  <tr><th>Assembled board</th><th>3D view</th><th>Layout</th></tr>
  <tr>
    <td width="33%"><img src="docs/images/bare-board.jpg" alt="Assembled control board" width="100%"></td>
    <td width="33%"><img src="docs/images/pcb-3d.png" alt="PCB 3D view" width="100%"></td>
    <td width="33%"><img src="docs/images/pcb-layout.png" alt="PCB layout" width="100%"></td>
  </tr>
</table>

The built board uses CSD17577Q5A FETs (the schematic symbols still list CSD17570Q5B).

![CAD view of the blower and duct](docs/images/cad-blower-duct.png)

## Thermal captures

Taken with a TopDON thermal camera during development (14 November 2025).

| Cold side: coldest spot 33.4 °F | Control board under load: hottest spot 61.0 °C |
| --- | --- |
| ![Thermal capture of the cold side](docs/images/thermal-plate.jpg) | ![Thermal capture of the control board](docs/images/thermal-control-board.jpg) |

## Design calculator

**[Open the TEC drive calculator](https://jakabo27.github.io/Dog-Cooling-Mat/)** to see output filter ripple,
FET temperature and gate driver load for a given FET, PWM frequency and filter.

## Repository layout

| Folder | Contents |
| --- | --- |
| `firmware/` | CircuitPython code and the libraries it uses |
| `hardware/` | Altium Designer schematics and PCB |
| `mechanical/` | Wood frame cut list and drawings, and [3D models](mechanical/3d) (STEP and Fusion) |
| `docs/` | Web calculator, design spreadsheet (LC filter, FET selection, gate drive) and images |

![Wood frame](docs/images/cad-frame.png)

## Running the firmware

1. Install CircuitPython 9.2.x on a Raspberry Pi Pico 2 W.
2. Copy the contents of `firmware/` to the `CIRCUITPY` drive.

## Notes

- The vendor `.IntLib` component libraries and Altium output job files are not included.
- This is a personal project that switches high currents and sits under a dog. If you build one, add your own
  fusing and over-temperature protection.

![Blitzen approves](docs/images/dog-on-mat-yawn.jpg)

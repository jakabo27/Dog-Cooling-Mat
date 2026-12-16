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

`HALF_POWER_MODE` in `firmware/code.py` (on by default) powers only part of the TEC channels.

## The PCB

| Assembled board | 3D view | Layout |
| --- | --- | --- |
| ![Assembled control board](docs/images/bare-board.jpg) | ![PCB 3D view](docs/images/pcb-3d.png) | ![PCB layout](docs/images/pcb-layout.png) |

![CAD view of the blower and duct](docs/images/cad-blower-duct.png)

## Thermal captures

Taken with a TopDON thermal camera during development (14 November 2025).

| Cold side: coldest spot 33.4 °F | Control board under load: hottest spot 61.0 °C |
| --- | --- |
| ![Thermal capture of the cold side](docs/images/thermal-plate.jpg) | ![Thermal capture of the control board](docs/images/thermal-control-board.jpg) |

## Repository layout

| Folder | Contents |
| --- | --- |
| `firmware/` | CircuitPython code and the libraries it uses |
| `hardware/` | Altium Designer schematics and PCB |
| `mechanical/` | Wood frame cut list and drawings |
| `docs/` | Design calculations (LC filter, FET selection, gate drive) and images |

![Wood frame](docs/images/cad-frame.png)

## Running the firmware

1. Install CircuitPython 9.2.x on a Raspberry Pi Pico 2 W.
2. Copy the contents of `firmware/` to the `CIRCUITPY` drive.

## Notes

- The vendor `.IntLib` component libraries and Altium output job files are not included.
- This is a personal project that switches high currents and sits under a dog. If you build one, add your own
  fusing and over-temperature protection.

![Blitzen approves](docs/images/dog-on-mat-yawn.jpg)

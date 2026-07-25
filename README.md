# Kaleidoscope

Create kaleidoscopic patterns. 

![complex, monochrome](output/kaleidoscope_12301.svg)


## Installation

The only thing required is Python3.11+ which includes `tomllib` for reading the config files.

## Usage

```bash
python3 main.py
```

The output is written to `kaleidoscope_<seed>.svg`.

## Configuration

[config.toml](/config.toml) holds all the configuration for the kaleidoscope, it should be self-explanatory.

## Examples

There are examples in [output](/output)

## Plotting

Though there is an optimise module, the script can create thousands of paths.  Plotting should be possible, but expect it to be slow.  A potential improvement would be to remove occluded paths before writing the SVG.

## More like this

+ [truchet](https://github.com/JasmineElm/truchet) - Create svgs of truchet tiles
+ [plotting](https://github.com/JasmineElm/plotting) - Generate plots in svg format
+ [lsys](https://github.com/JasmineElm/lsys) - Create svg images based on l-systems
+ [svg-cleaner](https://github.com/JasmineElm/svg-cleaner) - Clean up svg files
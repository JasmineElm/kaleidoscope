#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tomllib
from pathlib import Path
from modules.kaleidoscope import KaleidoscopeGenerator, invert_color
import modules.svg as svg

def main():
    config_path = Path("config.toml")
    if not config_path.exists():
        print("Error: config.toml not found.")
        return
        
    with open(config_path, "rb") as f:
        config = tomllib.load(f)
        
    paper_size = config["DEFAULT"].get("PAPER_SIZE", [800, 1200])
    bg_color = config["ZONES"].get("BACKGROUND_COLOR", config["DEFAULT"].get("BACKGROUND_COLOR", "white"))
    monochrome = config["ZONES"].get("MONOCHROME", config["DEFAULT"].get("MONOCHROME", False))
    invert = config["ZONES"].get("INVERT_COLOURS", config["DEFAULT"].get("INVERT_COLOURS", False))
    
    if monochrome:
        bg_color = "white"
        
    if invert:
        bg_color = invert_color(bg_color)
    
    seed = config["DEFAULT"].get("SEED", "")
    
    print(f"Generating kaleidoscope with seed: '{seed}' if specified, else random...")
    generator = KaleidoscopeGenerator(config, seed)
    
    print(f"Using actual seed: {generator.seed}")
    
    # Generate all paths
    print("Tracing paths...")
    paths_with_colors = generator.generate_all_paths()
    
    print(f"Generated {len(paths_with_colors)} path segments.")
    
    import modules.optimise as optimise
    print("Optimising paths...")
    opt_tol = config["DEFAULT"].get("OPTIMISATION_TOLERANCE", 2.5)
    paths_with_colors = optimise.optimise_paths(paths_with_colors, tol=opt_tol)
    print(f"Optimised down to {len(paths_with_colors)} compound paths.")
    
    # Convert to SVG tags
    svg_elements = []
    
    # We can get base styles from config
    line_style = config.get("LINE_STYLE", {})
    close_paths = config["DEFAULT"].get("CLOSE_PATHS", False)
    
    # Group paths by color
    paths_by_color = {}
    for path_points, color in paths_with_colors:
        paths_by_color.setdefault(color, []).append(path_points)
        
    for color, paths in paths_by_color.items():
        style = dict(line_style)
        style["stroke"] = color
        
        group_attrs = svg.dict_to_tags(style)
        svg_elements.append(f"<g {group_attrs}>")
        
        for path_points in paths:
            svg_path = svg.path(path_points, closed=close_paths)
            if svg_path:
                svg_elements.append(svg_path)
                
        svg_elements.append("</g>")
            
    # Build the final SVG
    print("Building SVG file...")
    drawable_area = [0, 0, paper_size[0], paper_size[1]]
    svg_list = svg.build_svg_file(paper_size, drawable_area, svg_elements, background=bg_color)
    
    output_dir = Path(config["DEFAULT"].get("OUTPUT_DIR", "."))
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_filename = output_dir / f"kaleidoscope_{generator.seed}.svg"
    print(f"Writing to {output_filename}...")
    svg.write_file(str(output_filename), svg_list)
    
    print("Done!")

if __name__ == "__main__":
    main()

import math
import random
from typing import Any

def invert_color(color: str) -> str:
    if color.lower() == "white": return "black"
    if color.lower() == "black": return "white"
    if color.startswith("#"):
        c = color[1:]
        if len(c) == 3:
            c = c[0]*2 + c[1]*2 + c[2]*2
        alpha = ""
        if len(c) == 8:
            alpha = c[6:]
            c = c[:6]
        if len(c) == 6:
            r = 255 - int(c[0:2], 16)
            g = 255 - int(c[2:4], 16)
            b = 255 - int(c[4:6], 16)
            return f"#{r:02x}{g:02x}{b:02x}{alpha}"
    return color

class KaleidoscopeGenerator:
    def __init__(self, config: dict[str, Any], seed: str | int | None = None):
        self.config = config
        self.width = config["DEFAULT"]["PAPER_SIZE"][0]
        self.height = config["DEFAULT"]["PAPER_SIZE"][1]
        self.center_x = self.width / 2
        self.center_y = self.height / 2
        
        # Initialize random seed
        if seed is None or seed == "":
            seed = random.randint(0, 1000000)
        self.rng = random.Random(seed)
        self.seed = seed
        
        self.medallion_radius = config["ZONES"].get("MEDALLION_RADIUS", 150)
        self.field_margin = config["ZONES"].get("FIELD_MARGIN", 100)
        self.border_shape = config["ZONES"].get("BORDER_SHAPE", "rectangular")

    def get_zone(self, x: float, y: float) -> str:
        """Determine which zone a point is in."""
        nx = abs(x - self.center_x)
        ny = abs(y - self.center_y)
        
        if self.border_shape == "rectangular":
            if nx > self.center_x - self.field_margin or ny > self.center_y - self.field_margin:
                return "BORDER"
        else:
            dist = math.sqrt(nx*nx + ny*ny)
            if dist > min(self.center_x, self.center_y) - self.field_margin:
                return "BORDER"
                
        dist = math.sqrt(nx*nx + ny*ny)
        if dist < self.medallion_radius:
            return "MEDALLION"
            
        return "FIELD"
        
    def pick_color(self, zone: str) -> str:
        """Pick a color based on the zone."""
        monochrome = self.config["ZONES"].get("MONOCHROME", self.config["DEFAULT"].get("MONOCHROME", False))
        invert = self.config["ZONES"].get("INVERT_COLOURS", self.config["DEFAULT"].get("INVERT_COLOURS", False))
        
        color = "black"
        
        if not monochrome:
            zones_config = self.config["ZONES"]
            base_color = zones_config.get(f"{zone}_BASE", "black")
            accents = zones_config.get(f"{zone}_ACCENTS", [])
            
            color = base_color
            if accents and self.rng.random() < 0.3:
                color = self.rng.choice(accents)
                
        if invert:
            color = invert_color(color)
            
        return color

    def apply_symmetry(self, path: list[tuple[float, float]]) -> list[list[tuple[float, float]]]:
        """Apply kaleidoscopic symmetry: N folds of rotations, plus a reflection for each."""
        folds = self.config["DEFAULT"].get("SYMMETRY_FOLDS", 4)
        symmetric_paths = []
        angle_increment = (2 * math.pi) / folds
        
        for i in range(folds):
            angle = i * angle_increment
            
            rotated_path = []
            reflected_path = []
            
            for x, y in path:
                dx = x - self.center_x
                dy = y - self.center_y
                
                # Rotate original
                nx = dx * math.cos(angle) - dy * math.sin(angle)
                ny = dx * math.sin(angle) + dy * math.cos(angle)
                rotated_path.append((self.center_x + nx, self.center_y + ny))
                
                # Reflect across vertical axis (dx -> -dx), then rotate
                rx = -dx
                ry = dy
                nx_ref = rx * math.cos(angle) - ry * math.sin(angle)
                ny_ref = rx * math.sin(angle) + ry * math.cos(angle)
                reflected_path.append((self.center_x + nx_ref, self.center_y + ny_ref))
                
            symmetric_paths.append(rotated_path)
            symmetric_paths.append(reflected_path)
            
        return symmetric_paths

    def generate_shape(self, x: float, y: float, size: float, shape_type: str) -> list[tuple[float, float]]:
        rotation = self.rng.uniform(0, 2 * math.pi)
        
        def rotate(pt_list):
            rotated = []
            for px, py in pt_list:
                dx = px - x
                dy = py - y
                nx = dx * math.cos(rotation) - dy * math.sin(rotation)
                ny = dx * math.sin(rotation) + dy * math.cos(rotation)
                rotated.append((x + nx, y + ny))
            return rotated

        if shape_type == "square":
            return rotate([
                (x - size, y - size),
                (x + size, y - size),
                (x + size, y + size),
                (x - size, y + size),
                (x - size, y - size)
            ])
        elif shape_type == "triangle":
            return rotate([
                (x, y - size),
                (x + size, y + size),
                (x - size, y + size),
                (x, y - size)
            ])
        elif shape_type == "circle":
            # For a circle that works well with Catmull-Rom cubic beziers,
            # we need a sufficient number of points around the circumference.
            points = []
            num_points = 12
            for i in range(num_points):
                angle = (2 * math.pi * i) / num_points
                points.append((x + size * math.cos(angle), y + size * math.sin(angle)))
            points.append(points[0]) # Close it
            return rotate(points)
        elif shape_type in ["hexagon", "pentagon"]:
            points = []
            sides = 6 if shape_type == "hexagon" else 5
            for i in range(sides):
                angle = (2 * math.pi * i) / sides
                points.append((x + size * math.cos(angle), y + size * math.sin(angle)))
            points.append(points[0]) # Close it
            return rotate(points)
        elif shape_type == "star":
            points = []
            sides = 5
            inner_size = size * 0.4
            for i in range(sides * 2):
                angle = (math.pi * i) / sides
                r = size if i % 2 == 0 else inner_size
                points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
            points.append(points[0]) # Close it
            return rotate(points)
        elif shape_type == "spiral":
            points = []
            turns = self.rng.uniform(2, 5)
            num_points = int(turns * 12)
            for i in range(num_points):
                t = i / max(1, num_points - 1)
                angle = t * turns * 2 * math.pi
                r = t * size
                points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
            return rotate(points)
        return []

    def generate_all_paths(self) -> list[tuple[list[tuple[float, float]], str]]:
        """Generate all paths and return a list of (path, color) tuples."""
        num_lines = self.config["DEFAULT"].get("NUMBER_OF_LINES", 1000)
        min_size = self.config["DEFAULT"].get("MIN_SHAPE_SIZE", 10.0)
        max_size = self.config["DEFAULT"].get("MAX_SHAPE_SIZE", 50.0)
        all_lines = []
        
        shapes = ["square", "triangle", "circle", "spiral", "hexagon", "pentagon", "star"]
        excluded = self.config["DEFAULT"].get("EXCLUDED_SHAPES", [])
        shapes = [s for s in shapes if s not in excluded]
        if not shapes:
            shapes = ["circle"]
        
        for _ in range(num_lines):
            # Seed points strictly in the bottom-right quadrant (x > center_x, y > center_y)
            sx = self.rng.uniform(self.center_x, self.width)
            sy = self.rng.uniform(self.center_y, self.height)
            
            zone = self.get_zone(sx, sy)
            color = self.pick_color(zone)
            
            shape_type = self.rng.choice(shapes)
            size = self.rng.uniform(min_size, max_size)
            
            original_path = self.generate_shape(sx, sy, size, shape_type)
            
            if original_path:
                symmetric_paths = self.apply_symmetry(original_path)
                for p in symmetric_paths:
                    all_lines.append((p, color))
                    
        return all_lines

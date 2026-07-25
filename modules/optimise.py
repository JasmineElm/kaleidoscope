import math

def distance_sq(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    return (p1[0] - p2[0])**2 + (p1[1] - p2[1])**2

def optimise_paths(paths_with_colors: list[tuple[list[tuple[float, float]], str]], tol: float = 1e-4) -> list[tuple[list[tuple[float, float]], str]]:
    """
    Joins paths of the same color that have touching endpoints.
    """
    # Group by color
    paths_by_color: dict[str, list[list[tuple[float, float]]]] = {}
    for path, color in paths_with_colors:
        if color not in paths_by_color:
            paths_by_color[color] = []
        # Copy the path so we can modify it safely in-place if needed
        paths_by_color[color].append(list(path))
        
    optimised_paths = []
    tol_sq = tol * tol
    
    for color, paths in paths_by_color.items():
        if not paths:
            continue
            
        merged_paths = []
        unmerged = list(paths)
        
        while unmerged:
            current_path = unmerged.pop(0)
            
            # Keep trying to grow current_path by finding touching paths in unmerged
            changed = True
            while changed:
                changed = False
                for i in range(len(unmerged)-1, -1, -1):
                    candidate = unmerged[i]
                    
                    # Check the 4 possible endpoint matches
                    # current_path[-1] == candidate[0] -> extend
                    if distance_sq(current_path[-1], candidate[0]) <= tol_sq:
                        current_path.extend(candidate[1:])
                        unmerged.pop(i)
                        changed = True
                        break
                    # current_path[-1] == candidate[-1] -> reverse candidate and extend
                    elif distance_sq(current_path[-1], candidate[-1]) <= tol_sq:
                        candidate.reverse()
                        current_path.extend(candidate[1:])
                        unmerged.pop(i)
                        changed = True
                        break
                    # current_path[0] == candidate[-1] -> prepend candidate
                    elif distance_sq(current_path[0], candidate[-1]) <= tol_sq:
                        current_path = candidate + current_path[1:]
                        unmerged.pop(i)
                        changed = True
                        break
                    # current_path[0] == candidate[0] -> reverse candidate and prepend
                    elif distance_sq(current_path[0], candidate[0]) <= tol_sq:
                        candidate.reverse()
                        current_path = candidate + current_path[1:]
                        unmerged.pop(i)
                        changed = True
                        break
            
            merged_paths.append(current_path)
            
        for mp in merged_paths:
            optimised_paths.append((mp, color))
            
    return optimised_paths

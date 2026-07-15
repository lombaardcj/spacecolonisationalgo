import pygame
import sys
import random
from pygame.math import Vector2

# Pygame Display Settings
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
TARGET_FPS = 30

NODE_NUMBER = 1
ATTRACTORS_NUMBER = 200
NODE_SIZE = 5
NODE_STEP_SIZE = NODE_SIZE * 1.5

nodes = []
nodes_speed = []
attractors = []

# Initialize node in centre of screen bounds
node_pos = Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
nodes.append(node_pos)

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Multiplayer Turn-Based Game")
clock = pygame.time.Clock()

def init_simulation():
    global nodes, attractors
    nodes = []
    attractors = []
    for i in range(ATTRACTORS_NUMBER):
        # Initialize attractors at random within screen bounds
        attractor_pos = Vector2(
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT)
        )
        attractors.append(attractor_pos)

    # Initialize node in centre of screen bounds
    for i in range(NODE_NUMBER):
        node_pos = Vector2(
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT)
        )
        nodes.append(node_pos)
        nodes_speed.append(NODE_STEP_SIZE)

def draw_nodes(screen, nodes):
    for node in nodes:
        pygame.draw.circle(screen, pygame.Color("#2F00FF"), (int(node.x), int(node.y)), NODE_SIZE)

def draw_attractors(screen, attractors):
    for attractor in attractors:
        pygame.draw.circle(screen, pygame.Color("#00FF00"), (int(attractor.x), int(attractor.y)), NODE_SIZE)
  
def step_simulation(screen, nodes, attractors, _distance):
    # First calculate per node the nearest attractors. Important: So for each attractor, only one node is chosen as nearest
    # Once all attractors have been assigned to their nearest node, move each node towards the average position of its assigned attractors.
    # For each node:
    # 1. Calculate the net force vector of these attractors of 1/distance for each node
    # 2. Keep the existing node
    # 3. Create a new node a fixed distance in this force vector direction (normalised)
    # When a node reaches an attractor (within a threshold), the attractor is removed from the simulation.

    # First calculate per node the nearest attractors. Important: So for each attractor, only one node is chosen as nearest
    attractor_assignments = {i: [] for i in range(len(nodes))}
    for attractor in attractors:
        nearest_node_index = None
        nearest_distance = float('inf')
        for i, node in enumerate(nodes):
            distance = node.distance_to(attractor)
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_node_index = i
        attractor_assignments[nearest_node_index].append(attractor)
    
    # Draw the assignments for debugging
    for i, node in enumerate(nodes):
        assigned_attractors = attractor_assignments[i]
        for attractor in assigned_attractors:
            pygame.draw.line(screen, pygame.Color("#FF0000"), (int(node.x), int(node.y)), (int(attractor.x), int(attractor.y)), 1)

    # Now move each node towards the average position of its assigned attractors
    new_nodes = []
    for i, node in enumerate(nodes):
        assigned_attractors = attractor_assignments[i]
        if assigned_attractors:
            net_force = Vector2(0, 0)
            for attractor in assigned_attractors:
                direction = attractor - node
                distance = direction.length()
                if distance > 0:
                    force_magnitude = 1 / distance
                    net_force += direction.normalize() * force_magnitude
            if net_force.length() > 0:
                net_force = net_force.normalize() * nodes_speed[i]  # Move a fixed distance towards the net force direction
                new_node_pos = node + net_force

                # Keep the existing node
                new_nodes.append(node)
                # Create a new node at the new position
                new_nodes.append(new_node_pos)

                # create a node speed entry for the new node
                nodes_speed.append(nodes_speed[i]*1.02) # Slightly increase speed for new node

                # Draw movement for debugging
                pygame.draw.line(screen, pygame.Color("#0000FF"), (int(node.x), int(node.y)), (int(new_node_pos.x), int(new_node_pos.y)), 2)
            else:
                new_nodes.append(node)
        else:
            new_nodes.append(node)

    # Update nodes with new positions
    nodes[:] = new_nodes

    # Remove attractors that have been reached by nodes
    threshold = NODE_STEP_SIZE
    remaining_attractors = []
    for attractor in attractors:
        reached = False
        for node in nodes:
            if node.distance_to(attractor) < threshold:
                reached = True
                break
        if not reached:
            remaining_attractors.append(attractor)
    attractors[:] = remaining_attractors

    # Increase distance for next step
    return _distance + NODE_STEP_SIZE

sim_tick_counter = 0

sim_paused = False

init_simulation()
restart_ticker = 0

distance = 0

while True:
    sim_tick_counter += 1
    # Process events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_SPACE:
                # Step simulation: move nodes towards nearest attractor
                sim_paused = not sim_paused

    if sim_tick_counter % 5 == 0 and not sim_paused:
        distance = step_simulation(screen, nodes, attractors, distance)

    if len(attractors) == 0:
        sim_paused = True
        restart_ticker += 1
        if restart_ticker > TARGET_FPS * 3:
            init_simulation()
            restart_ticker = 0

    # Clear screen with theme background color
    screen.fill(pygame.Color('#121212'))

    # Print current number of nodes and attractors
    font = pygame.font.SysFont(None, 24)
    info_text = f'Nodes: {len(nodes)}  Attractors: {len(attractors)}  Distance: {distance:.2f}  {"PAUSED" if sim_paused else "RUNNING"}'
    text_surface = font.render(info_text, True, pygame.Color('#FFFFFF'))
    screen.blit(text_surface, (10, 10))

    # Draw nodes
    draw_nodes(screen, nodes)

    # Draw attractors
    draw_attractors(screen, attractors)

    # Update display
    pygame.display.flip()
    clock.tick(TARGET_FPS)

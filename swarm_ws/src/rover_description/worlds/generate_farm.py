import random

# Farm Configuration
NUM_ROWS = 10
PLANTS_PER_ROW = 20
ROW_SPACING = 1.5      # Distance between rows (meters)
PLANT_SPACING = 0.6    # Distance between plants in a row (meters)
WEED_PROBABILITY = 0.2 # 20% chance for weed

# Start the XML string
world_xml = """<?xml version="1.0" ?>
<sdf version="1.6">
  <world name="agricultural_field">
    <scene>
      <ambient>0.8 0.8 0.8 1.0</ambient>
      <background>0.7 0.7 0.7 1.0</background>
      <shadows>false</shadows>
    </scene>
    <include>
      <uri>model://sun</uri>
    </include>
    
    <model name="dirt_ground">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
        </collision>
        <visual name="visual">
          <cast_shadows>false</cast_shadows>
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <material>
            <ambient>0.35 0.24 0.13 1.0</ambient>
            <diffuse>0.45 0.31 0.17 1.0</diffuse>
            <specular>0.05 0.05 0.05 1.0</specular>
          </material>
        </visual>
      </link>
    </model>
"""

plant_counter = 0

# Generate the grid of plants
for row in range(NUM_ROWS):
    for col in range(PLANTS_PER_ROW):
        # Base coordinates
        x = col * PLANT_SPACING
        y = row * ROW_SPACING

        # Add a tiny bit of random noise so it looks natural (-0.05m to +0.05m)
        x += random.uniform(-0.05, 0.05)
        y += random.uniform(-0.05, 0.05)

        # Randomize rotation slightly so they don't all face the exact same way
        yaw = random.uniform(0, 3.14)

        # Decide if it's a crop or a weed
        if random.random() < WEED_PROBABILITY:
            model_name = "invasive_weed"
            entity_name = f"weed_{plant_counter}"
        else:
            model_name = "sesame_crop"
            entity_name = f"crop_{plant_counter}"

        # Add the model to the XML
        world_xml += f"""
    <include>
      <name>{entity_name}</name>
      <uri>model://{model_name}</uri>
      <pose>{x} {y} 0 0 0 {yaw}</pose>
    </include>"""

        plant_counter += 1

# Close the XML string
world_xml += """
  </world>
</sdf>
"""

# Save to a new file
with open("massive_farm.world", "w") as f:
    f.write(world_xml)

print(f"Successfully generated massive_farm.world with {plant_counter} total plants!")

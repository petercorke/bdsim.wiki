import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.transforms as transforms
from matplotlib.animation import FuncAnimation

# 1. Setup the figure and axis
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(-5, 5)
ax.set_ylim(-2, 4)
ax.set_aspect("equal")
ax.grid(True, linestyle="--")

# Draw the horizontal track
ax.axhline(0, color="black", lw=1.5)

# 2. Define geometry constraints
cart_w, cart_h = 1.0, 0.6
pole_w, pole_h = 0.1, 2.0

# Pivot point relative to the cart: top-middle
pivot_x_rel = cart_w / 2.0
pivot_y_rel = cart_h

# 3. Create the patches at the origin (0,0)
# Cart anchor is bottom-left, so we center it horizontally at X=0
cart = patches.Rectangle(
    (-cart_w / 2, 0),
    cart_w,
    cart_h,
    linewidth=1.5,
    edgecolor="blue",
    facecolor="lightblue",
)

# Pole anchor is bottom-left. Center it horizontally at X=0, resting at Y=0
pole = patches.Rectangle(
    (-pole_w / 2, 0), pole_w, pole_h, linewidth=1.5, edgecolor="red", facecolor="salmon"
)

ax.add_patch(cart)
ax.add_patch(pole)


# 4. Animation Initialization
def init():
    # Return the patches so the blitting engine knows what to draw
    return cart, pole


# 5. Animation Update Function
def update(frame):
    # Linear mock data for the prototype
    # Cart moves from -3 to 3, Pole rotates through a full circle
    t = frame / 100.0
    cart_x = -3.0 + 6.0 * (frame / 100)
    pole_angle_deg = frame * 3.6  # 0 to 360 degrees

    # --- Cart Transformation ---
    # Shift the cart horizontally by cart_x
    cart_trans = transforms.Affine2D().translate(cart_x, 0) + ax.transData
    cart.set_transform(cart_trans)

    # --- Pole Transformation ---
    # 1. Rotate the pole around its own bottom-center (0,0 in its local space)
    # 2. Translate it to match the cart's current absolute pivot position
    pivot_x_abs = cart_x
    pivot_y_abs = pivot_y_rel

    pole_trans = (
        transforms.Affine2D()
        .rotate_deg(pole_angle_deg)
        .translate(pivot_x_abs, pivot_y_abs)
    ) + ax.transData

    pole.set_transform(pole_trans)

    return cart, pole


# 6. Run the animation
# 101 frames to cycle through the mock data smoothly
ani = FuncAnimation(fig, update, frames=101, init_func=init, blit=True, interval=30)

plt.show()

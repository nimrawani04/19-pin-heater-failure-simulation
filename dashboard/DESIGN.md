---
name: NACIE-UP pin bundle simulator
description: A white engineering plate with black contours, gray metal and orange powered pins.
colors:
  primary: "#ff632e"
  trace: "#f55b28"
  ink: "#19191c"
  action: "#1a1a1d"
  secondary: "#595a60"
  faint: "#d2d3d5"
  paper: "#ffffff"
  inactive: "#f3f3f4"
typography:
  display:
    fontFamily: 'Georgia, "Times New Roman", serif'
    fontSize: "clamp(26px, 2.45vw, 38px)"
    fontWeight: 400
    lineHeight: 1.06
    letterSpacing: "-0.028em"
  body:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "14px"
    fontWeight: 400
  label:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "13px"
    fontWeight: 500
rounded:
  control: "4px"
  pin: "50%"
spacing:
  gap: "8px"
  gutter: "clamp(20px, 2.5vw, 42px)"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.paper}"
    rounded: "{rounded.control}"
    typography: "{typography.label}"
  button:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  pin:
    backgroundColor: "{colors.primary}"
    rounded: "{rounded.pin}"
  pin-off:
    backgroundColor: "{colors.inactive}"
    rounded: "{rounded.pin}"
  switch-on:
    backgroundColor: "{colors.ink}"
    width: "39px"
    height: "22px"
---

## Overview

Follow the orange, black and gray engineering plates in `IITB/output/twin-figures/plates/check.jpg`. Keep the page white and the orthographic view still until the reader rotates it.

## Colors

Orange identifies powered pins and the calculated thermal or electrical trace. Keep pin numbers visible on both orange and gray caps in Top view. Use a solid orange trace for powered pins and a dashed gray trace for disabled pins. Distinguish inlet and outlet with separate dash patterns.

## Typography

Georgia carries titles, italic figure numbers and readings. Arial carries units, controls and axes. Use tabular numerals for values that change during playback.

## Layout

Align the Run setup and Run data folder tabs with the top of the viewport frame. At 850 px or narrower, place the assembly above the workspace. Keep the 3–4–5–4–3 arrangement in Detail. Overlay annotations without moving the drawing or controls.

## Elevation & Depth

Outline the visible surfaces and shade cylindrical steel in gray. Thin leaders connect outlined, numbered circles to their components. Keep the drawing and plot readable in a standalone vector export.

## Components

Use compact rectangular buttons for actions. The numbered caps in Detail are the only pin switches. Preserve the pin IDs and the units on all plot axes.

## Test 1 · Historical workspace

The original dashboard remains available at index.html. Test 1 separates the viewport and simulation controls with a resizable splitter. Reset and export remain global. Local view controls stay inside the left frame. Input groups, readings, output selection and time playback follow the order of a simulation run. Orange marks active pins, the selected result tab and the plotted response. Text labels and pressed states provide additional cues. White plotting surfaces and fine grey dividers preserve the original figure style.

Design references include [MATLAB desktop panels](https://www.mathworks.com/help/matlab/matlab_env/change-the-desktop-layout.html), [Blender editor headers](https://docs.blender.org/manual/en/3.1/interface/window_system/regions.html), the [OMEdit plotting perspective](https://openmodelica.org/doc/OpenModelicaUsersGuide/OpenModelicaUsersGuide-v1.24.2.pdf#page=138) and [W3C text contrast guidance](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum). These informed the custom layout. No external UI framework is required.

# Linked helper context assignment

Original source, Storage and allocation facts are reused. Actual linked cast,
assignment and concrete store copy the retained original context pointer into
the helper-context local in three internal steps, preserving other blocks,
caller frame, permissions and allocation frontier.

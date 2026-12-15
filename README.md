# LibConnect — Core DSA demo

A simplified educational prototype for Marikina Polytechnic College Library. It demonstrates laptop borrowing, desktop PC use and Content Creation Laboratory walk-in use. The original cloud project is separate and unchanged. All inventory and student names are fictional; no real accounts or bookings are supported. Data resets when the server stops. CCL time-slot scheduling, login, roles, cloud authentication and database persistence are deliberately outside this demo.

## Start

1. Extract the folder and open it in VS Code or a terminal.
2. Install Python 3.10 or newer if needed (no pip dependencies).
3. Run `python app.py` (Windows: `py app.py`).
4. Open http://127.0.0.1:8000 in a browser. Stop using Ctrl+C.

This single-user local demo uses Python's built-in HTTP server rather than Flask, to avoid installing dependencies. HTML/CSS/vanilla JavaScript are unchanged as technologies. Do not expose this development server to the public internet. GitHub can hold the source, but Supabase/Render are not required. No SQLite is used.

## Demonstration (10–15 minutes)

- 2 min: introduce both members, real-world problem, stack, and mapping of DSA concepts.
- 3 min: show `demo.py` (ADTs and workflows) and `dsa.py` (actual node-based implementations).
- 5 min: enqueue Demo A, B and C for laptop borrowing. Serve twice and show A then B. Observe new sessions at the linked-list head; return A and show the node removed. Request the CCL twice using two distinct names; after serving the first, attempt to serve the second, and show the error without removing the waiting request. Return the lab and serve again. Search ID 105 (initial path 104 → 106 → 105 if the tree is unmodified) and invalid ID 999. Add IDs 200 and 201, undo and show 201 disappears first; undo again. Delete idle ID 104 to demonstrate two-child BST deletion, then observe sorted inventory. Attempt to serve an empty queue and explain safe handling; the UI disables empty operations, and backend tests verify errors.
- 2 min: compare identical datasets in the Big-O panel. At 1,023 keys, the last-key search uses 1,023 comparisons in a linked list or a skewed BST and 10 in the balanced BST. Discuss why ordinary BST worst case remains O(n), and note timing varies.
- Both partners speak and show the running app. Capture 3–5 actual screenshots for the official documentation template. Do not mark tests as passed until run.

## Required concepts

| Concept | Module | Core operation |
|---|---|---|
| ADT | demo.py | Resource, Request, Session, Action encapsulate domain records |
| Linked List | dsa.py | Head insertion O(1); search/delete by ID best O(1), average/worst O(n) |
| Stack | dsa.py | push/pop/peek O(1), LIFO undo |
| Queue | dsa.py | enqueue/dequeue/front O(1), separate FIFO queues |
| BST | dsa.py | insert/search/delete O(1) best, O(log n) average under random insertion, O(n) worst; In-Order O(n) |
| Big-O | dsa.py | measured comparisons and single-run timing for identical keys |

All structures store O(n) elements; individual iterative operations use O(1) auxiliary space except In-Order traversal O(h). ADT field access is O(1). End-to-end workflows can require additional traversals for validation, allocation, and rendering. Benchmark tree construction is not included in the lookup measurements.

## Test

Run `python -m unittest -v`. Browser interface is supplied as actual HTML/JS; automated tests verify the server endpoints and data-structure workflows. No real institution policies or operational claims are made.

DEMO ITEM PICTURES

The .jpg files here are drawn pictures for the 8 demo items.
"python manage.py seed_demo_data" copies them into each demo item.
The file name must match the item name, for example:
   Claw hammer      ->  claw-hammer.jpg
   Aluminium ladder ->  aluminium-ladder.jpg

To use a real photo instead, replace the .jpg with your own photo
(same file name, 5:4 shape such as 1000 x 800 pixels), delete db.sqlite3
and media/, then run migrate, seed_data and seed_demo_data again.

Members upload their own photos from the "List an Item" page.

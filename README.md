CSCI351 P2P Project
===================================

**Authors:** Kashyap Bendapudi(ksb4864@rit.edu) and Mathew Prokuda(mlp1769@rit.edu)

**Course:** CSCI 351

Overview
--------
This project is a simple peer to peer file sharing application made in Python. It allows multiple machines to connect to each other and share files, as long as they are on the same network.
The application uses a command line interface that allows users to discover their peers, request files across the shared network, and allows for the user to view what files their peers hold.
The application is designed in a way that only allows files to be shared as long as those files are located in a specific directory called "data". This data folder must be located in the same 
working directory as the p2p.py file. This was implemented to ensure users do not share files that they do not want to share.

How to Run
----------

Write your instructions here. For example:

1. Install requirements: ``pip install -r requirements.txt``
2. Run on each machine: ``python p2p.py``
3. Use the ``peers`` command to see discovered peers.
4. Use ``request <filename>.<filetype>`` to download a file. EX: request example.txt

Note: Files must be split with underscores, hyphens, or dots instead of spaces. For example, if you want to share a file called "example file.txt", you must rename it to "example_file.txt" and place it in the data folder.
CSCI351 P2P Project Documentation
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

Known files will be listed when the user types the peers command. This then lists the peers and their subsequent files located in their
data folder. The user can then request a file from a peer by using the request command followed by the filename. As long as the file is located in the data folder of the peer, it will be sent to the user and downloaded into their data folder.

Note: Files must be split with underscores, hyphens, or dots instead of spaces. For example, if you want to share a file called "example file.txt", you must rename it to "example_file.txt" and place it in the data folder.

Module Reference: p2p.py
-------------------------

.. automodule:: p2p
   :members:
   :undoc-members:
   :show-inheritance:

Sources:
-------------------------
https://github.com/bmuller/kademlia/blob/34b47f6b95bf599024ee6424f3ccfa1dd556d741/README.md?plain=1#L26

https://en.wikipedia.org/wiki/Distributed_hash_table

https://replit.com/discover/how-to-build-a-p2p-payment-app

https://medium.com/@amannagpal4/how-to-create-your-own-decentralized-file-sharing-service-using-python-2e00005bdc4a

https://stackoverflow.com/questions/1704646/the-easiest-dht-to-implement
---
agent: agent
---
Define the task to achieve, including specific requirements, constraints, and success criteria.

// Phase 1

1. The goal of this project is to create a block blast game that identical to the one found and popularized in the Apple App store

2. The design of this project should be machine-learning oriented, with the final goal in mind to be that a user can downlaod this program from github, press play on this program, and then given the current state of the board (should start blank) and three blocks (not unique, but differ according to the block blast algorithm) see exactly the best placement for the blocks. Ensure that the scores and multipliers follow exactly as BlockBlast does

3. I am very new to programming and all of this ML/AI stuff. Your goal is to first
  - build the block blast game exaclty as it is written in the Apple App Store (or a very similar equivalent). Use good UI/UX design technique when doing so.
  - iterate and test upon what you have first built to ensure that is plays EXACTLY like the game

4. We will then onboard ML techniques to analyze how to best play the game. We will iterate on this over 1,000,000 times, or however long it takes to achieve that an AI can play this game optimally with each turn it is given

5. Finally, we will hand control over to the user, and when it is the user's turn, outline where to place what blocks given the three blocks they are given each turn, to ensure the user can attain the highest score possible.

// Phase 1 bugs and corrections

1. Please make the UI a whole lot better. I want more colors (red, orange, yellow, green blue, purple, violet) but don't let them conflict
  - in addition, add a more suitable background

2. Within the UI, add more functionality. Add a home screen to start with, and user's can see highscore, new game, etc. Add the necessary backend things for this to happen seemlessly, and ask questions where necessary.

3. When a user can clear a row (score) indicate that with some visual cue on the UI that the row is about to be cleared, or that the user has the possibility of scoring when the piece is hovered over that specific place on the board
  - make the game board bigger as well, so it is more like a web app rather than a mobile simulator.
  - additionally, the blocks in the UI sometimes (when they are big blocks) go over one another. 
  - make sure to include all 19 possible shpes in the block blast shapes list. It will be added in the context window.
4. Please test additionally, and somehow, play the game yourself to pick out any irregularities or bugs, and notice me of the bugs you have found and how you will fix them. 

5. Analyze the real game (BlockBlast on Apple store) more, and i will provide resources if needed, and better up the UI/UX on our current game

6. Please add all of those and the necessary code (backend) for highscore, saving and loading. I also want to add that user's on one device may have a different highscore. For example, on ONE device, you should be able to add users. Firstly, before the home screen, you should be able to pick the user you want to play as, Nick for example, and then the home screen and start screen launches (add that as well). Within that, there should be all functionality, and within settings, a new tab so you can change the name of your user, and the avatar. There should be premade avatars (from the web is fine), and an option to upload from your device as well (mac and windows). Does this make sense? If not, reprompt me later and I will explain more after the fixes in this prompt.
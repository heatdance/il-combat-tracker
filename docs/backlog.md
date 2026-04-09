# Backlog

P1.

## 1. [ ] **Refactor FE Code**: FE is fully written by agents, it's not validated. Make sure:
- code is commented properly to document/explain decisions.
- extensive logging logic is in place both for HTTP events and WebSocket messages.
- functions are safeguarded and best practices are fulfilled.

## 2. [ ] **Refactor BE Code**: BE is written by a learning human. Make sure:
- code is commented properly to document/explain decisions.
- extensive logging logic is in place both for HTTP events and WebSocket messages.
- functions are safeguarded and best practices are fulfilled.

## 3. [ ] **Refactor Tests**: validate current coverage, rewrite tests:
- E2E using playwright
- Backend Tests using pytest

P2.

## 1. [ ] **Move Initiative Roll to Player Side**: Currently the logic for rolling initiative is stored on the GM side. Instead, we need to make sure the roll is made by a player via a simple algo:
- on battle start we scan all active player sessions and assign one player randomly to be "init roller"
- while roll is not done, init roller and all players see a dimmed screen and a initiative roll modal
- if the assigned player rolls the die (1d6), the initiative is assigned, the players are notified and the battle starts
- if the player doesn't roll we have a fork:
-- if the assigned player disconnects or is kicked, we pick a new init roller among active sessions
-- if all players disconnect, we empty init roller and assign the first one to reconnect (even a new player)

## 2. [ ] **Token State Switch**: Currently all creature tokens have one stance. We need to add an ability to switch token mid-battle to a different stance with a simple animation.
- this is needed for special enemy attacks to better signalize a type of attack

## 3. [ ] **Add PDF Viewer for Character Sheet**:

## 4. [ ] **Add Status Effects**:

Normal.

## 1. [ ] **Add Graceful Transitions**: Currently most event just happen by redirecting users to relevant pages. At best, a flash message is shown. We need to make transition between states more graceful. For example (not limited by):
- Spectator to Player
- Player kicked
- Battle start
- Battle finish
- Turn switch
- All characters marked turn

## 2. [ ] **Make Dice Roll Animations**: Currently our dice roller is a simple random generator. We can animate specific types of dice thrown: d2 (coin), d4, d6, d8, d12, d20, d100.


// What each button of the club's page does. What must happen in the tap itself (the microphone, the first sound) stands before any await.

import { PRESSES as OF_A_CLUB } from "../presses.js";
import { PRESSES as OF_THE_TALK } from "./talk/presses.js";

export const PRESSES = { ...OF_A_CLUB, ...OF_THE_TALK };

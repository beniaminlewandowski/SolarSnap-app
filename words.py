"""Every sentence people can read in the app, in one place. Change the text between the quotes and nothing else.

Keep anything in {curly brackets}: the app puts a number or a name there. **Two stars** make text bold.
"""

# ---------------- THE MENU ON THE LEFT ----------------
MENU_MAIN = "SolarSnap"
MENU_ADVICE = "Cleaning and Inspection Advice"
MENU_DEMO = "Exhibition Demo Model"

# ---------------- LINKS AT THE TOP OF EVERY PAGE ----------------
LINK_MAIN = "Take me to the main model page"
LINK_ADVICE = "Take me to the advice page"
LINK_DEMO = "Take me to the exhibition demo page"

# ---------------- SHARED BY SEVERAL PAGES ----------------
BAD_PHOTO = "This photo could not be opened. Please try a JPG or PNG."
CHECK_FAILED = "The check did not work. Please try again in a minute."
BUTTON_CAMERA = "Take a photo"
BUTTON_GALLERY = "Choose from gallery"
BUTTON_CHOOSE = "Choose a photo"
SENDING = "Sending your photo..."
HOW_TITLE = "How it works"
NEW_PHOTO = "Check another photo"
DISCLAIMER = "SolarSnap is a school science project. It can be wrong and does not provide a professional opinion or result."

# ---------------- MAIN PAGE: TOP ----------------
MAIN_TITLE = "SolarSnap"
MAIN_INTRO = "Take a photo of all your panels. SolarSnap checks the entire photo first, then zooms in and checks each panel individually."
MAIN_UPLOAD = "Photo of your panels"
MAIN_BUSY = "Finding your panels and checking each one..."

# ---------------- MAIN PAGE: THE ADVICE BOX ----------------
CLEAN_NOW = "### Needs cleaning\nThere is enough dirt or droppings here to be worth cleaning. Ask a professional cleaner."
CLEAN_LATER = "### Maybe clean later\nA few panels have noticeable dirt or droppings, but most look fine. Rain may wash some of it off. If it is still there next month, plan a clean."
CLEAN_RECHECK = "### Take another photo in about 2 weeks\nSolarSnap saw something, but not enough to say that you need a clean. Check whether rain has washed it off."
CLEAN_LIGHT = "### Light droppings, no cleaning needed\nThe marks are small and cover very little of your panels. Check again in 2 months."
CLEAN_NOTHING = "### No cleaning needed\nNo dirt or droppings were found. Check again in a few months' time. Please note: very small marks can be missed."
DAMAGE_LIKELY = "### Needs inspection\nThis may be damage. Do not touch the panels. Ask a qualified solar installer to look at them."
DAMAGE_UNSURE = "### Possible damage, not sure\nOur two AI models disagree. Try to take a closer photo without glare. If it still shows damage, ask a qualified solar inspector to inspect it."
SNOW = "### Snow on the panels\nIt usually melts or slides off by itself. Take another photo when it has gone."
WHERE_PANELS = "Panels affected: {numbers}"
WHERE_WHOLE = "Seen on the entire photo."
MORE_ADVICE = "Get inspection advice"

# ---------------- MAIN PAGE: THE PICTURES ----------------
PART_WHOLE = "The entire photo"
YOUR_PHOTO = "Your photo"
WHOLE_RESULT = "Entire photo: {result}"
PART_PANELS = "Your panels"
NO_PANELS = "Our image recognition model did not find any separate panels, so only the entire photo was checked. A photo that shows the edges of the panels clearly might work better."
PANELS_NOTE = "Panels at the edge of the photo may be cut off or left out."
PART_ZOOM = "Each panel, zoomed in"
PANEL_RESULT = "Panel {number}: {result}"
NOT_SURE = " (not sure, the models disagree)"
SEEN = {
    "Clean": "nothing found",
    "Dirt": "dirt seen",
    "Bird-drop": "droppings seen",
    "Damage": "possible damage",
    "Snow": "snow seen",
    "Light Dirt": "light dirt, no cleaning needed",
    "Light Bird-drop": "light droppings, no cleaning needed",
}

# ---------------- MAIN PAGE: HOW IT WORKS ----------------
MAIN_HOW_1 = "An outlining AI (SAM 3) finds the panels. Our own code numbers them, cuts each one out and straightens it. Our two AI models, a detector and a classifier, check the photo as a whole and then every panel individually. AI models shrink photos before they look at them, so checking one panel at a time keeps small marks visible."
MAIN_HOW_2 = "By our own definition, marks that cover less than 2% of a panel count as light. The app says \"Needs cleaning\" when both models see a problem on the entire photo and it covers 2% or more of the panels, or when at least half of the panels have 2% or more covered."

# ---------------- ADVICE PAGE: TOP AND QUESTIONS ----------------
ADVICE_TITLE = "Cleaning and Inspection Advice"
ADVICE_INTRO = "A photo can't show everything. Answer 5 quick questions to see whether your panels need a check."
ADVICE_SURVEY = "**Most owners never check.** In our survey of 41 solar panel owners, 34 said their panels had never been inspected."
ASK_INSTALLED = "How long ago were your panels installed?"
INSTALLED = ["Less than 2 years ago", "2 to 5 years ago", "More than 5 years ago", "I don't know"]
ASK_INSPECTED = "When did an installer last inspect them?"
INSPECTED = ["In the last 2 years", "2 to 5 years ago", "More than 5 years ago", "Never", "I don't know"]
ASK_OUTPUT = "Are some panels consistently making less power than others on your app?"
OUTPUT = ["No", "Yes", "I don't check it"]
ASK_SIGNS = "From the ground, can you see cracked glass, burn marks, loose panels or hanging wires?"
SIGNS = ["No", "Yes", "I can't see them well"]
ASK_DIRT = "Is there dirt or droppings that rain has not washed off?"
DIRT = ["No", "Yes", "I'm not sure"]
ADVICE_BUTTON = "Get my advice"
ADVICE_MISSING = "Please answer all 5 questions first."

# ---------------- ADVICE PAGE: ANSWERS ABOUT INSPECTION ----------------
INSPECT_NOW = "### Call an installer now\nWhat you can see could be dangerous. Keep away from the panels and wires, and do not touch them."
INSPECT_OUTPUT = "### Ask an installer to check them\nLower output can come from dirt, shade or potentially a fault that a photo can't show."
INSPECT_PHOTO = "### Ask an installer to check them\nYour SolarSnap photo showed possible damage."
INSPECT_BOOK = "### Book an inspection\nYour panels are due a check, even if nothing looks wrong."
INSPECT_FIRST = "### Plan your first inspection\nYour panels are still new, but they need a first check 1 to 2 years after they were installed."
INSPECT_SOON = "### An inspection is due\nIt has been at least 2 years since your last one. Book the next one now."
INSPECT_FIND_OUT = "### Find out when they were last inspected\nLook at your paperwork or ask your installer. If nobody knows, book an inspection."
INSPECT_TIMING = "### Every solar panel owner needs inspections\n- **First inspection:** 1 to 2 years after the panels are installed\n- **After that:** every 2 to 3 years\n\n**Why?** Loose wiring, hidden cracks and failing parts often can't be seen from the ground or in a photo. This is true even if your panels look clean and work well."
INSPECT_OK = "### Your inspections are up to date\nPlan the next one now, so that you don't forget it."

# ---------------- ADVICE PAGE: ANSWERS ABOUT CLEANING AND PHOTOS ----------------
WASH_YES = "### Plan a clean\nMarks that stay after rain won't usually go by themselves. Ask a professional cleaner."
WASH_NO = "### No cleaning needed for now\nRain keeps most panels fairly clean. Look at them again in 2 to 3 months."
WASH_UNSURE = "### Check them with a photo\nTake a photo from the ground and let SolarSnap look at it on the main page."
PHOTO_NONE = "You haven't checked a photo yet. You can do that on the main page."
PHOTO_CLEAR = "**Your last SolarSnap photo:** we didn't find anything that suggests damage. A photo can miss faults, so it's still important to have your panels inspected every 2 to 3 years, especially if they never have been."
PHOTO_DAMAGE = "**Your last SolarSnap photo:** it showed possible damage."
PHOTO_CLEAN = "**Your last SolarSnap photo:** it showed something that may require cleaning. Follow the cleaning advice on the main page."
OUTPUT_TIP = "**Tip:** look at your electricity output once a month. A sudden drop is often the first sign of a problem."
SIGNS_TIP = "**Tip:** if you can't see your panels well, zoom in with your phone camera from the ground."
MAIN_LINK = "Check a photo"

# ---------------- ADVICE PAGE: HOW IT WORKS ----------------
ADVICE_HOW = "This page uses fixed rules, not AI. The times come from 8 installers we contacted in Leinster: a first check within 1 to 2 years, then one every 2 to 3 years. Your answers are not saved after you close the app."
INSTALLERS_NOTE = "We contacted 8 different installers. The average time they suggested between inspections was 2.2 years."

# ---------------- EXHIBITION DEMO PAGE ----------------
DEMO_TITLE = "Exhibition Demo Model"
DEMO_INTRO = "**1.** Stick some white patches, our pretend bird droppings, on the small solar panel, or leave it clean.\n\n**2.** Take a photo of it so that the entire panel fits in the picture."
DEMO_NOTE = "This is a small AI made only for our stand. It only knows this panel, so it answers Clean or Droppings whatever you show it. It is completely unreliable for real-world panels and images from the web."
DEMO_HOW_PHOTO = "Take the photo with"
DEMO_PHONE = "Phone camera"
DEMO_WEBCAM = "Laptop webcam"
DEMO_SNAP = "Take a photo of the panel"
DEMO_BUSY = "Looking at the panel..."
DEMO_CLEAN = "### Clean\nNo droppings seen. {sure} sure."
DEMO_DROPPINGS = "### Droppings\nThis panel needs cleaning. {sure} sure."
DEMO_UNSURE = "### Not sure\nBest guess: {name}, {sure} sure. Hold the panel closer and try again."
DEMO_AGAIN = "Try another photo"

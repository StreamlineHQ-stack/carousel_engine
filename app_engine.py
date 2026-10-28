import json
import random

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot"):
    raw_input = input_text.strip() if input_text else "Core Strategy"
    
    # Clean up topic for smooth copywriting flow
    clean_topic = raw_input
    if clean_topic.lower().startswith(("why is ", "how to ", "what is ", "why do ")):
        clean_topic = clean_topic.split(" ", 2)[-1]

    # --- ADVANCED DYNAMIC PERMUTATION MATRICES ---
    hooks = [
        f"The Brutal Truth About {raw_input}",
        f"Why Everything You Know About {clean_topic} Is Wrong",
        f"The Hidden Cost of Ignoring {raw_input}",
        f"Stop Doing {raw_input} The Hard Way",
        f"The Real Reason Most People Fail at {clean_topic}"
    ]
    
    problems = [
        f"Most creators and professionals fail at {clean_topic.lower()} because they rely on outdated advice and disjointed tactics.",
        f"Trying to navigate {raw_input.lower()} through sheer guesswork leads to high friction, constant burnout, and stalled momentum.",
        f"The biggest bottleneck with {clean_topic.lower()} isn't a lack of effort—it's a complete lack of a repeatable system.",
        f"Relying on ad-hoc strategies for {raw_input.lower()} guarantees inconsistent results and wasted resources."
    ]
    
    agitations = [
        f"Every single day you delay optimizing your approach to {raw_input.lower()} wastes valuable hours, drains your energy, and leaves prospective revenue on the table.",
        f"While you're figuring out {clean_topic.lower()} through trial and error, your peers are scaling past you using structured execution frameworks.",
        f"The longer you ignore the operational friction in {raw_input.lower()}, the harder it becomes to achieve predictable, stress-free growth."
    ]
    
    solutions = [
        f"Enter the streamlined blueprint: a zero-friction system built specifically to master {clean_topic} without the fluff.",
        f"The solution is an engineered framework designed to cut through the noise around {raw_input.lower()} and deliver immediate results.",
        f"What you need is a repeatable, modular protocol that transforms how you handle {clean_topic} from the ground up."
    ]
    
    proofs = [
        f"Engineered specifically for modern operators tackling {clean_topic.lower()} who value clean execution and zero wasted time.",
        "Built using battle-tested direct-response architecture to maximize engagement, high visual contrast, and viewer retention.",
        f"Designed to cut straight through the complexity of {raw_input.lower()} with precision step-by-step logic."
    ]
    
    actions = [
        f"Stop guessing with {raw_input.lower()}, stop spinning your wheels, and start executing with precision infrastructure today.",
        f"Take control of your workflow for {clean_topic.lower()}, eliminate friction, and deploy a system that actually works.",
        "Implement this framework consistently and watch how fast your operational momentum shifts."
    ]
    
    ctas = [
        "Comment 'SYSTEM' below or check the link in bio right now to unlock the complete toolkit.",
        "Save this post for later, share it with a peer who needs it, and tap the link in bio to get started.",
        "Want the exact templates we use? Drop a comment below or check the link in our bio."
    ]

    # Build randomized, dynamic deck referencing the user's exact input
    selected_deck = []
    
    # Slide 1: Hook
    selected_deck.append({
        "category": "HOOK",
        "title": random.choice(hooks),
        "content": f"Most creators struggling with {raw_input.lower()} lack a systematic, friction-free execution framework to break through the plateau."
    })
    
    # Intermediate Slides
    for i in range(1, slide_count - 1):
        if i == 1:
            title, content = "Why Standard Approaches Fail", random.choice(problems)
        elif i == 2:
            title, content = "The True Cost of Inaction", random.choice(agitations)
        elif i == 3:
            title, content = "The Streamlined Solution", random.choice(solutions)
        elif i == 4:
            title, content = "Engineered for Efficiency", random.choice(proofs)
        else:
            title, content = "Take Control Today", random.choice(actions)
            
        selected_deck.append({
            "category": f"STEP {i}",
            "title": title,
            "content": content
        })
        
    # Final Slide: CTA
    selected_deck.append({
        "category": "CTA",
        "title": "Secure Your Access Now",
        "content": random.choice(ctas)
    })
            
    return json.dumps(selected_deck[:slide_count]), "⚡ High-Performance Carousel Engine Active"
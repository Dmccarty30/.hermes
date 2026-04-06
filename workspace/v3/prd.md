# **Product Requirements Document: Journeyman Jobs**

## **Overview**

Journeyman Jobs is a mobile application designed exclusively for IBEW (International Brotherhood of Electrical Workers) Journeymen who are currently unemployed and listed on the official Out-Of-Work books[cite: 1]. The app aims to simplify and modernize the often outdated, complex, and confusing processes associated with finding and accepting job calls through individual local union halls[cite: 1]. It provides a centralized platform for members to view available jobs, manage their status on various out-of-work books, and receive timely notifications[cite: 1, 4]. The core value proposition is speeding up and enhancing the job-seeking process for unemployed IBEW Journeymen[cite: 2]. Users must be in good standing with their home local (dues paid) and unemployed to utilize the core job-finding features[cite: 1].

## **Core Features**

* **User Authentication & Profile Management:**
  * **What it does:** Allows users to sign up, log in, and manage their profile information, including classification, preferences, credentials, and certifications[cite: 1, 4]. A domain account `ticketnumber@twochecks.today` will be created upon registration[cite: 1].
  * **Why it's important:** Securely identifies users, stores essential information for job matching and book signing, and allows personalization.
  * **How it works:** Users input information via forms during onboarding and can update it later in their profile section[cite: 4]. The system validates credentials and potentially uses this info to filter job eligibility[cite: 1].
* **Job Board & Bidding:**
  * **What it does:** Displays up-to-date job calls scraped from local union websites[cite: 4]. Allows eligible users (unemployed, on the books) to view details and bid on jobs directly through the app[cite: 1, 4]. Filters jobs based on user credentials[cite: 1].
  * **Why it's important:** Centralizes job opportunities, streamlining the search and application process.
  * **How it works:** The app scrapes data from local union sites[cite: 4]. Users navigate to the job board, view calls, and tap to bid. If a user doesn't meet requirements based on their profile, a pop-up notifies them[cite: 1]. Bids are submitted electronically[cite: 4].
* **Out-of-Work Book Management:**
  * **What it does:** Allows users to sign and re-sign out-of-work books for various locals through the app[cite: 1, 4]. For users with the "Tramp Ticket" subscription, this process can be automated for selected locals[cite: 1]. Requires user attestation of unemployment[cite: 4].
  * **Why it's important:** Simplifies the crucial step of maintaining active status on multiple out-of-work lists, which is often manual and time-consuming.
  * **How it works:** Users select locals to sign/re-sign. The app facilitates the process, potentially requiring communication with the user's home local for Letters of Introduction[cite: 4]. Automation is a premium feature[cite: 1].
* **Notifications System:**
  * **What it does:** Sends crucial, real-time notifications to users regarding job call updates (e.g., call filled, user awarded job), reminders (e.g., re-sign reminder), and status changes [e.g., user removed from book after taking a job](cite: 1, 4).
  * **Why it's important:** Keeps users informed instantly, which is critical in the time-sensitive nature of job calls. The app heavily depends on this[cite: 1].
  * **How it works:** Triggered by events like job status changes in the database or scheduled reminders. Notifications are pushed to the user's device.
* **User Rating System:**
  * **What it does:** Rates and ranks users based on their activity (books signed, jobs bid on, jobs awarded) to gauge their integrity and seriousness[cite: 1]. Aims to prevent users from flooding books or bidding on jobs they have no intention of taking[cite: 1].
  * **Why it's important:** Maintains the integrity of the platform and ensures locals aren't overwhelmed by non-serious applicants. High ratings might unlock privileges [like signing all available books for subscribers](cite: 1).
  * **How it works:** The system tracks user actions and applies an algorithm to generate a rating. Trends (e.g., signing books nationwide but only taking local jobs) are identified. Users may be notified of problematic behavior, potentially leading to restrictions[cite: 1].
* **Subscription Service ("Tramp Ticket"):**
  * **What it does:** A premium subscription offering enhanced features like automated book signing/re-signing and potentially full access to bid on all eligible jobs[cite: 1, 4]. Requires an additional consent form[cite: 4].
  * **Why it's important:** Provides added convenience and access for serious traveling workers, generating revenue for the app.
  * **How it works:** Users opt-in and pay through a paywall[cite: 4]. Subscribed status unlocks specific features within the app.
* **Content & Resources:**
  * **What it does:** Provides access to resources like the "Tramp Travel Guide" (possibly an E-book) and potentially a Union Portal[cite: 4].
  * **Why it's important:** Adds value beyond job finding, supporting the traveling worker lifestyle.
  * **How it works:** Dedicated sections within the app provide access to this curated content[cite: 4].

## **User Experience**

* **User Personas:**
  * **Primary:** IBEW Journeyman Lineman (or other classification) [cite: 2] who is currently out of work, registered on one or more local out-of-work books, and actively seeking employment, potentially willing to travel ["Tramp"](cite: 1). Needs a quick, reliable way to find jobs and manage their status[cite: 2]. Tech proficiency may vary.
  * **Secondary:** Union Representative [potential future persona for data insights](cite: 1).
* **Key User Flows (based on [cite: 4]):**
    1. **Onboarding:** Open App -> Sign Up/Log In -> Agree to Consent Forms -> Onboarding Questions (Classification, Goals, Preferences) -> Profile Created.
    2. **Job Discovery & Bidding:** Log In -> Check "Out of Work" Status -> Navigate to Job Board -> View Job Calls -> Select Job -> Bid on Job -> Receive Notification of Outcome.
    3. **Book Management:** Log In -> Navigate to Book Signing Screen -> Select Locals -> Sign/Re-sign Books (Attest to Unemployment) -> (If Subscribed: Manage Automation).
    4. **Subscription:** Log In -> Access Paywall -> Purchase Tramp Ticket Subscription -> Agree to Additional Consent -> Unlock Premium Features.
* **UI/UX Considerations:**
  * **Simplicity & Clarity:** The app must be straightforward to navigate, countering the complexity of the existing system[cite: 1].
  * **Real-time Data:** Job board and book status information needs to be accurate and displayed promptly.
  * **Notifications:** Must be clear, timely, and actionable.
  * **Trust & Transparency:** Clear consent forms [cite: 4] and explanations of data usage [cite: 1] are crucial. Explicit confirmation of unemployment status is required for job-related actions[cite: 4].
  * **Accessibility:** Consider varying levels of tech comfort among users.

## **Technical Architecture**

*(Based on provided documents, specific technical choices aren't detailed, but requirements imply the following components)*

* **System Components:**
  * Mobile Application (iOS/Android - implied by "mobile app company" context in [cite: 3])
  * Backend Server/API Layer
  * Database (to store user profiles, preferences, job data, book status, ratings, subscriptions, consent records)
  * Web Scraping Service (to pull job data from union websites) [cite: 4]
  * Notification Service (Push notifications)
* **Data Models (Conceptual):**
  * User (Profile info, credentials, classification, preferences, subscription status, rating, signed books list, bids)
  * Local Union (Contact info, website URL for scraping, book rules)
  * Job Call (Details, requirements, status, associated local)
  * Book Record (User ID, Local ID, Sign Date, Re-sign Date, Status)
  * Bid (User ID, Job ID, Timestamp, Status)
  * Notification (User ID, Message, Timestamp, Type, Read Status)
  * Consent Record (User ID, Form Type, Timestamp, Agreement Status)
* **APIs and Integrations:**
  * Internal APIs between mobile app and backend.
  * Potential future APIs for Union Portal access or direct data exchange (instead of scraping).
  * Third-party payment gateway integration[cite: 2].
  * (No other external APIs explicitly mentioned in provided docs).
* **Infrastructure Requirements:**
  * Cloud hosting platform (e.g., AWS, Azure, GCP - implied by scalability needs).
  * Servers for backend, database, scraping tasks.
  * Development, Testing, and Production environments[cite: 2].

## **Development Roadmap**

*(Focusing on scope per the template, not timelines)*

* **MVP Requirements:**
    1. User Account Creation & Profile Management (Basic info, classification).
    2. Consent Forms (Initial user agreement, unemployment attestation).
    3. Manual Job Board Display (Scraping basic job info from a limited set of locals).
    4. Manual Book Signing Interface (User selects local, app records intent - assumes manual follow-up initially).
    5. Basic Notification System (Job won/lost).
    6. User Profile Screen (View/Update info).
    7. Core UI Shell (Bottom navigation, basic screens).
* **Future Enhancements (Phase 2, 3, etc.):**
    1. Job Bidding Functionality.
    2. Automated Notification Triggers (Re-sign reminders, call status changes).
    3. User Rating System implementation.
    4. "Tramp Ticket" Subscription & Paywall integration.
    5. Automated Book Signing/Re-signing feature (requires significant integration/process definition).
    6. Advanced Profile Features (Credentials/Certs upload & validation).
    7. Job Filtering based on Credentials.
    8. User Rating impact (e.g., blocking non-serious users, unlocking features).
    9. Expansion of scraped locals.
    10. Resources section (Tramp Travel Guide, Union Portal).
    11. Letter of Introduction request feature.
    12. Data Analytics & Reporting for internal use and potentially local chapters[cite: 1].

## **Logical Dependency Chain**

1. **Foundation:** User Account System (Sign up, Login, Basic Profile) & Consent Mechanism[cite: 4]. This is needed to identify and authorize any user.
2. **Core Visibility:** Ability to display scraped Job Call Data [Job Board screen](cite: 4). Need something for users to see early.
3. **Core Action (Manual):** Interface for users to manually indicate they want to Sign a Book[cite: 4].
4. **Essential Communication:** Basic Notification System framework[cite: 1].
5. **Interactive Core:** Job Bidding capability[cite: 4]. Depends on User Accounts and Job Board.
6. **Automation Layer 1:** Automated Notifications for job outcomes/reminders. Depends on Bidding and Book Signing data.
7. **Premium Features:** Subscription/Paywall, followed by features it unlocks [Automated Signing, Full Job Access](cite: 1, 4). Depends on User Accounts.
8. **Integrity Feature:** User Rating System. Depends on tracking bids and book signings over time[cite: 1].
9. **Refinement:** Advanced profile features (certs), job filtering. Depends on Profile system.
10. **Value Add:** Resources section[cite: 4]. Can be added relatively independently once core navigation exists.

*(Pacing involves getting basic user accounts, job viewing, and manual book signing functional first to provide initial value and test core concepts. Bidding and notifications follow closely. Automation and rating are subsequent layers.)*

## **Risks and Mitigations**

* **Technical Challenges:**
  * **Web Scraping Reliability:** Union websites change, breaking scrapers.
    * *Mitigation:* Build robust, adaptable scrapers; monitor for failures; potentially pursue official data partnerships with locals long-term.
  * **Real-time Data Sync:** Ensuring job/book status is always current.
    * *Mitigation:* Efficient background updates, potential use of real-time databases or protocols (e.g., WebSockets if direct integration occurs). Design for graceful handling of stale data.
  * **Scalability:** Handling potentially large numbers of users and frequent data updates.
    * *Mitigation:* Use scalable cloud infrastructure; optimize database queries; design efficient backend processes. Performance testing[cite: 2].
* **Figuring out the MVP that we can build upon:**
  * **Risk:** Building too much or too little, missing core user needs initially.
    * *Mitigation:* Focus on the absolute core flow: View Jobs, Manage Book Status manually. Gather user feedback early and iterate based on the Logical Dependency Chain. Prioritize features that solve the biggest pain points identified in the Overview[cite: 1].
* **Resource Constraints:**
  * **Risk:** Limited time, budget, or development personnel.
    * *Mitigation:* Strict adherence to MVP scope; phased rollout of features; potentially using cross-platform development frameworks to reduce effort[cite: 3]; explore outsourcing non-core components if necessary[cite: 3].
* **Adoption & Trust:**
  * **Risk:** Users hesitant to adopt a new system or trust it with sensitive employment actions. Union politics/resistance.
    * *Mitigation:* Extreme focus on reliability and security[cite: 2]; transparency about processes; clear communication and user support; obtaining endorsements or partnerships with locals if possible. Explicit consent forms are key[cite: 4].
* **Platform Integrity:**
  * **Risk:** Users abusing the system [signing books without intent to travel/work](cite: 1).
    * *Mitigation:* Implement the User Rating system; enforce consequences outlined in consent forms[cite: 1, 4]; clear communication of rules.
* **Compliance:**
  * **Risk:** Failing to meet data privacy (GDPR/CCPA) or other regulations[cite: 2, 3].
    * *Mitigation:* Implement security best practices[cite: 2]; clear privacy policies; obtain explicit user consent[cite: 4]; consult legal counsel[cite: 3].

## **Appendix**

* **Research Findings:** (Referencing insights primarily from `Journeyman Jobs Best Business Practices.md` [cite: 1] and user flow logic from `User Data Flow.md` [cite: 4])
  * Target users (IBEW Journeymen) face difficulties with current union hall job processes[cite: 1].
  * Key requirements include being unemployed and on Out-Of-Work books[cite: 1].
  * Book signing/re-signing is a critical, often manual, task for users.
  * Timely notifications are highly valuable[cite: 1].
  * Potential for user 'gaming' the system exists and needs management[cite: 1].
* **Technical Specifications:** (Details not provided in source documents - requires further definition)
  * Specific platforms (iOS/Android versions to support).
  * Choice of programming languages/frameworks (e.g., Swift, Kotlin, React Native, Flutter, Python for backend/scraping suggested in [cite: 2]).
  * Database technology choice.
  * API design specifics.

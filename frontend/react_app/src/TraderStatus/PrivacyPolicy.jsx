import React from "react";
import { Link } from "react-router-dom";
import NHeader from "../Home/NHeader";
import Footer from "../ui/Footer";
import styles from "./styles/PrivacyPolicy.module.css";

const PrivacyPolicy = () => {
    const lastUpdated = "November 25, 2026";

    return (
        <>
            <NHeader />

            <main className={styles.page}>

                <div className={styles.document}>

                    <div className={styles.heading}>
                        <span className={styles.label}>LEGAL DOCUMENTATION</span>

                        <h1>Privacy Policy</h1>

                        <p className={styles.subtitle}>
                            Your privacy matters to us. Learn how SmartNotes
                            collects, uses, stores and protects your information.
                        </p>

                        <p className={styles.updated}>
                            Last Updated: {lastUpdated}
                        </p>
                    </div>

                    <div className={styles.introduction}>
                        <p>
                            Welcome to SmartNotes. We are committed to
                            respecting your privacy and protecting your
                            personal information.
                        </p>

                        <p>
                            This Privacy Policy explains how SmartNotes
                            ("we", "our", or "us") collects, uses, processes,
                            stores and protects information when you use
                            our website and mobile application.
                        </p>

                        <p>
                            By accessing or using SmartNotes, you acknowledge
                            that you have read and understood this Privacy
                            Policy.
                        </p>
                    </div>


                    <section className={styles.section}>
                        <h2>1. Information We Collect</h2>

                        <p>
                            We collect information that you provide when
                            creating an account, using our services or
                            communicating with us.
                        </p>

                        <h3>1.1 Personal Information</h3>

                        <p>This may include:</p>

                        <ul>
                            <li>Your name or username.</li>
                            <li>Your email address.</li>
                            <li>Your phone number.</li>
                            <li>Your city and state of residence.</li>
                            <li>Other profile information you choose to provide.</li>
                        </ul>

                        <h3>1.2 User-Generated Content</h3>

                        <p>
                            When you use SmartNotes, we may collect and
                            store content you create or submit, including:
                        </p>

                        <ul>
                            <li>Generated and saved study notes.</li>
                            <li>Audio transcripts.</li>
                            <li>YouTube video links and associated transcripts.</li>
                            <li>Generated quizzes and quiz results.</li>
                            <li>Tasks and study timetables.</li>
                        </ul>

                        <h3>1.3 Audio Recordings</h3>

                        <p>
                            SmartNotes allows users to upload audio recordings
                            for transcription and note generation.
                        </p>

                        <p>
                            Uploaded audio recordings are processed to provide
                            the requested service and deleted after processing.
                            We do not intend to retain the original uploaded
                            recordings as part of your saved content.
                        </p>

                        <p>
                            Transcripts, notes and other materials generated
                            from the recordings may be stored in your account
                            until you delete them or delete your account.
                        </p>

                        <h3>1.4 YouTube Information</h3>

                        <p>
                            When you submit a YouTube video link, SmartNotes
                            may retrieve the video's transcript and process
                            it to generate study materials.
                        </p>

                        <p>
                            We may store submitted YouTube links, retrieved
                            transcripts and generated content in your account.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>2. How We Use Your Information</h2>

                        <p>
                            We use collected information to operate,
                            maintain and improve SmartNotes.
                        </p>

                        <p>Specifically, we use your information to:</p>

                        <ul>
                            <li>Create and manage your user account.</li>
                            <li>Authenticate users and secure account access.</li>
                            <li>Provide audio transcription services.</li>
                            <li>Retrieve and process YouTube transcripts.</li>
                            <li>Generate AI-powered notes and study materials.</li>
                            <li>Create quizzes and learning activities.</li>
                            <li>Save and manage your notes, tasks and timetables.</li>
                            <li>Manage purchases and package allocations.</li>
                            <li>Send account verification and password reset emails.</li>
                            <li>Send necessary service-related notifications.</li>
                            <li>Respond to support requests and inquiries.</li>
                            <li>Maintain the security and reliability of our services.</li>
                        </ul>
                    </section>


                    <section className={styles.section}>
                        <h2>3. Artificial Intelligence and Third-Party Processing</h2>

                        <p>
                            SmartNotes uses third-party services to provide
                            certain features, particularly artificial
                            intelligence processing and YouTube transcript
                            retrieval.
                        </p>

                        <h3>3.1 Groq</h3>

                        <p>
                            We use Groq's AI services to process user content,
                            including audio transcription, translation where
                            necessary, note generation and quiz generation.
                        </p>

                        <p>
                            Content submitted for these features may be
                            transmitted to Groq for processing.
                        </p>

                        <h3>3.2 RapidAPI</h3>

                        <p>
                            We use a YouTube transcript retrieval service
                            accessed through RapidAPI to obtain available
                            transcripts from submitted YouTube video links.
                        </p>

                        <p>
                            Submitted video links may be processed through
                            this service to retrieve the corresponding
                            transcript.
                        </p>

                        <h3>3.3 Third-Party Service Providers</h3>

                        <p>
                            These providers process relevant information
                            to perform the services requested by users.
                            Their processing of information is also subject
                            to their respective privacy policies and terms.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>4. How We Store Your Information</h2>

                        <p>
                            SmartNotes uses third-party hosting and database
                            infrastructure to operate its services.
                        </p>

                        <h3>4.1 Backend Hosting</h3>

                        <p>
                            Our backend application is hosted using Render.
                        </p>

                        <h3>4.2 Database Storage</h3>

                        <p>
                            We use Neon PostgreSQL to store account
                            information, saved notes, transcripts, quizzes,
                            tasks and other relevant application data.
                        </p>

                        <p>
                            Access to stored information is restricted
                            through application authentication and
                            authorization mechanisms.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>5. Data Security</h2>

                        <p>
                            We take reasonable technical and organizational
                            measures to protect your personal information
                            against unauthorized access, alteration,
                            disclosure or destruction.
                        </p>

                        <p>
                            However, no internet-based service or electronic
                            storage system can guarantee absolute security.
                            We therefore cannot guarantee that information
                            transmitted or stored electronically will always
                            remain completely secure.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>6. Sharing of Information</h2>

                        <p>
                            We do not sell your personal information to
                            third parties.
                        </p>

                        <p>
                            We may share relevant information with service
                            providers when necessary to operate SmartNotes,
                            including:
                        </p>

                        <ul>
                            <li>Groq for AI processing.</li>
                            <li>RapidAPI for YouTube transcript retrieval.</li>
                            <li>Render for backend hosting.</li>
                            <li>Neon for database storage.</li>
                            <li>Email service providers for account-related communications.</li>
                            <li>Google Play for purchase processing and verification when in-app purchases are available.</li>
                        </ul>

                        <p>
                            We may also disclose information where required
                            by applicable law or where necessary to protect
                            the rights, security and legitimate interests
                            of SmartNotes and its users.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>7. Payments and Purchases</h2>

                        <p>
                            SmartNotes plans to offer digital learning
                            packages through Google Play Billing in its
                            Android application.
                        </p>

                        <p>
                            Where purchases are made through Google Play,
                            payment transactions are handled by Google
                            according to its payment policies.
                        </p>

                        <p>
                            SmartNotes may receive and process purchase
                            information necessary to verify transactions,
                            allocate purchased packages and manage
                            entitlements associated with your account.
                        </p>

                        <p>
                            We do not request or store your complete
                            Google payment card details.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>8. Data Retention</h2>

                        <p>
                            We retain personal information and user-generated
                            content for as long as necessary to provide
                            SmartNotes services and maintain your account.
                        </p>

                        <p>
                            Specifically:
                        </p>

                        <ul>
                            <li>
                                Account information is retained while your
                                account remains active.
                            </li>

                            <li>
                                Saved notes, transcripts, quizzes, tasks
                                and study timetables remain associated
                                with your account until deleted.
                            </li>

                            <li>
                                Original uploaded audio recordings are
                                deleted after processing.
                            </li>

                            <li>
                                YouTube links and associated saved
                                transcripts may remain in your account
                                until deleted.
                            </li>
                        </ul>

                        <p>
                            Certain information may be retained where
                            required by applicable legal obligations.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>9. Account Deletion</h2>

                        <p>
                            You have the right to request deletion of
                            your SmartNotes account and associated
                            personal information.
                        </p>

                        <p>
                            Account deletion can be initiated through
                            the account deletion functionality available
                            within the SmartNotes application.
                        </p>

                        <p>
                            You may also visit our dedicated account
                            deletion page for information about requesting
                            deletion:
                        </p>

                        <Link
                            to="/delete-account"
                            className={styles.inlineLink}
                        >
                            SmartNotes Account Deletion
                        </Link>

                        <p>
                            When an account deletion request is completed,
                            associated account information and user-generated
                            content, including notes, transcripts, quizzes,
                            tasks and profile information, will be deleted.
                        </p>

                        <p>
                            Some information may be retained where
                            retention is required by applicable law.
                            Information held by third-party providers
                            may also be subject to their respective
                            retention and deletion policies.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>10. Your Privacy Rights</h2>

                        <p>
                            Depending on applicable privacy laws, you may
                            have rights concerning your personal information,
                            including the right to:
                        </p>

                        <ul>
                            <li>Request access to your personal information.</li>
                            <li>Request correction of inaccurate information.</li>
                            <li>Request deletion of your personal information.</li>
                            <li>Ask questions about how your information is processed.</li>
                            <li>Raise concerns about the handling of your information.</li>
                        </ul>

                        <p>
                            To exercise these rights, contact us using
                            the email address provided below.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>11. Children's Privacy</h2>

                        <p>
                            We do not knowingly collect personal information
                            from children in violation of applicable privacy
                            laws.
                        </p>

                        <p>
                            If you believe that a child has provided
                            personal information to SmartNotes in a manner
                            that violates applicable law, please contact us
                            so that we can investigate and take appropriate
                            action.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>12. Changes to This Privacy Policy</h2>

                        <p>
                            We may update this Privacy Policy from time
                            to time to reflect changes in our services,
                            technology, legal requirements or data
                            processing practices.
                        </p>

                        <p>
                            When changes are made, the updated policy
                            will be published on this page with a revised
                            Last Updated date.
                        </p>

                        <p>
                            We encourage users to review this page
                            periodically.
                        </p>
                    </section>


                    <section className={styles.section}>
                        <h2>13. Contact Us</h2>

                        <p>
                            If you have questions, concerns or requests
                            relating to this Privacy Policy or the handling
                            of your personal information, you can contact us:
                        </p>

                        <div className={styles.contactBox}>
                            <h3>SmartNotes</h3>

                            <p>
                                Privacy and Support Inquiries
                            </p>

                            <a href="mailto:isaacharu17@gmail.com">
                                isaacharu17@gmail.com
                            </a>
                        </div>
                    </section>


                    <div className={styles.bottomNote}>
                        <p>
                            Thank you for trusting SmartNotes with your
                            learning and productivity.
                        </p>
                    </div>

                </div>

            </main>

            <Footer />
        </>
    );
};

export default PrivacyPolicy;




// import React from "react";

// const PrivacyPolicy = () => {
//     return (
//         <div style={{
//             background: "#f4f5f7",
//             minHeight: "100vh",
//             padding: "50px",
//             color: "#171b20"
//         }}>
//             <h1>SmartNotes Privacy Policy</h1>
//             <p>If you can see this, the route is working correctly.</p>
//         </div>
//     );
// };

// export default PrivacyPolicy;
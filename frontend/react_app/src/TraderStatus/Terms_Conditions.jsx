import React from "react";
import NHeader from "../Home/NHeader";
import Footer from "../ui/Footer";
import styles from "./styles/Terms_Conditions.module.css";

const Terms_Conditions = () => {
    const lastUpdated = "November 26, 2026";

    return (
        <>
            <NHeader />

            <main className={styles.page}>
                <article className={styles.document}>

                    <header className={styles.header}>
                        <span className={styles.label}>LEGAL INFORMATION</span>
                        <h1>Terms & Conditions</h1>
                        <p className={styles.lastUpdated}>
                            Last Updated: {lastUpdated}
                        </p>

                        <p className={styles.introduction}>
                            Welcome to SmartNotes. These Terms and Conditions
                            govern your access to and use of the SmartNotes
                            website, mobile application, and related services.
                            By creating an account or using SmartNotes, you
                            agree to these Terms. If you do not agree, please
                            discontinue using the service.
                        </p>
                    </header>

                    <section className={styles.section}>
                        <h2>1. Acceptance of Terms</h2>
                        <p>
                            By accessing or using SmartNotes, you confirm that
                            you have read, understood, and agreed to these
                            Terms and Conditions and our Privacy Policy.
                        </p>
                        <p>
                            These Terms apply to all users of SmartNotes,
                            including visitors, registered users, and users
                            who purchase any of our available packages.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>2. Account Registration and Security</h2>
                        <p>
                            To access certain SmartNotes features, you may
                            need to create an account and provide information
                            such as your name, email address, and other
                            requested details.
                        </p>
                        <p>You agree to:</p>
                        <ul>
                            <li>Provide accurate and up-to-date information.</li>
                            <li>Keep your login credentials confidential.</li>
                            <li>
                                Take responsibility for activities carried
                                out through your account.
                            </li>
                            <li>
                                Notify us if you suspect unauthorized access
                                to your account.
                            </li>
                        </ul>
                        <p>
                            You must not create an account using false
                            information or impersonate another person.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>3. Description of SmartNotes Services</h2>
                        <p>
                            SmartNotes is a learning and productivity platform
                            designed to help users process educational
                            materials and organize their studies.
                        </p>
                        <p>Depending on your package and available features, SmartNotes may provide:</p>
                        <ul>
                            <li>Audio transcription.</li>
                            <li>YouTube video transcription.</li>
                            <li>AI-generated study notes and summaries.</li>
                            <li>AI-generated quizzes and assessments.</li>
                            <li>Study tasks and timetables.</li>
                            <li>Storage and management of generated learning materials.</li>
                        </ul>
                        <p>
                            We may modify, improve, add, or discontinue
                            features as the platform develops.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>4. AI-Generated Content and Accuracy</h2>
                        <p>
                            SmartNotes uses artificial intelligence and
                            third-party services to process certain materials
                            and generate transcripts, notes, summaries, and
                            quizzes.
                        </p>
                        <p>
                            AI-generated content may contain errors,
                            inaccuracies, omissions, or incomplete
                            information. Transcription quality may also vary
                            depending on audio quality, language, accents,
                            background noise, and the source material.
                        </p>
                        <p>You acknowledge that:</p>
                        <ul>
                            <li>
                                AI-generated content is provided as a learning
                                aid and should not be treated as guaranteed
                                accurate information.
                            </li>
                            <li>
                                You are responsible for reviewing and
                                verifying generated materials before relying
                                on them.
                            </li>
                            <li>
                                SmartNotes does not guarantee that generated
                                notes, transcripts, or quizzes will be
                                completely accurate or suitable for every
                                academic purpose.
                            </li>
                        </ul>
                        <p>
                            SmartNotes should not replace your own judgment,
                            research, or consultation of authoritative
                            educational materials.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>5. Packages, Credits, and Payments</h2>
                        <p>
                            SmartNotes offers different packages that provide
                            users with specific allocations of available
                            features, such as audio transcription, quizzes,
                            and YouTube transcription.
                        </p>
                        <p>
                            The features and allocations included in each
                            package will be displayed before purchase.
                        </p>

                        <h3>5.1 Credit Allocations</h3>
                        <ul>
                            <li>
                                Each package provides a defined allocation of
                                usage credits for its included features.
                            </li>
                            <li>
                                Credits are consumed when you use the
                                corresponding feature.
                            </li>
                            <li>
                                Once an allocation has been exhausted, you may
                                need to purchase another package to continue
                                using that feature.
                            </li>
                            <li>
                                Credits are assigned to the purchasing account
                                and are not transferable to another user.
                            </li>
                        </ul>

                        <h3>5.2 One-Time Purchases</h3>
                        <p>
                            SmartNotes packages are designed as one-time
                            purchases. Purchasing a package does not, by itself,
                            create a monthly or annual subscription or an
                            automatic recurring payment.
                        </p>
                        <p>
                            Users may purchase another package when they need
                            additional allocations.
                        </p>

                        <h3>5.3 Payment Processing</h3>
                        <p>
                            Payments made through supported app distribution
                            platforms will be processed according to the
                            applicable platform's payment terms and
                            requirements.
                        </p>
                        <p>
                            You are responsible for ensuring that your
                            payment information and purchase details are
                            correct.
                        </p>

                        <h3>5.4 Refunds and Purchase Issues</h3>
                        <p>
                            Refund requests, payment disputes, and purchase
                            cancellations are subject to the applicable
                            payment provider's policies and relevant consumer
                            protection laws.
                        </p>
                        <p>
                            Where a purchase is made through Google Play,
                            users should follow the applicable Google Play
                            procedures for purchase-related support and
                            refund requests.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>6. Acceptable Use</h2>
                        <p>
                            You agree to use SmartNotes responsibly and in
                            accordance with applicable laws.
                        </p>
                        <p>You must not:</p>
                        <ul>
                            <li>
                                Use SmartNotes for unlawful, fraudulent, or
                                harmful activities.
                            </li>
                            <li>
                                Attempt to gain unauthorized access to our
                                systems, accounts, or infrastructure.
                            </li>
                            <li>
                                Interfere with the operation, security, or
                                availability of the platform.
                            </li>
                            <li>
                                Reverse engineer, copy, or exploit parts of
                                the service except where permitted by law.
                            </li>
                            <li>
                                Upload content that infringes another
                                person's intellectual property or other
                                legal rights.
                            </li>
                            <li>
                                Use automated methods to abuse or overload
                                SmartNotes services.
                            </li>
                        </ul>
                        <p>
                            We reserve the right to investigate suspected
                            violations and take appropriate action.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>7. User Content and Intellectual Property</h2>

                        <h3>7.1 Your Content</h3>
                        <p>
                            You retain ownership of content that you own and
                            upload to SmartNotes, including audio recordings
                            and other learning materials.
                        </p>
                        <p>
                            You are responsible for ensuring that you have
                            the necessary rights or permissions to upload,
                            process, and use any material submitted to
                            SmartNotes.
                        </p>
                        <p>
                            By using the service, you grant SmartNotes
                            permission to process your submitted content
                            solely as reasonably necessary to provide,
                            maintain, and improve the requested services,
                            subject to our Privacy Policy.
                        </p>

                        <h3>7.2 SmartNotes Intellectual Property</h3>
                        <p>
                            The SmartNotes name, branding, website design,
                            application interface, software, and associated
                            intellectual property belong to SmartNotes or
                            their respective rights holders.
                        </p>
                        <p>
                            You may not reproduce, distribute, modify, or
                            commercially exploit these materials without
                            appropriate authorization.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>8. Third-Party Services and Content</h2>
                        <p>
                            SmartNotes may rely on third-party services to
                            provide certain features, including AI processing,
                            video transcription, hosting, and payment
                            processing.
                        </p>
                        <p>
                            SmartNotes may also allow users to submit links
                            to content hosted on external platforms, such as
                            YouTube.
                        </p>
                        <p>
                            Your use of third-party platforms and content
                            remains subject to their respective terms,
                            policies, and restrictions.
                        </p>
                        <p>
                            SmartNotes does not claim ownership of content
                            hosted by third parties. You are responsible for
                            ensuring that your use of external content
                            complies with applicable laws and the rights of
                            its owners.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>9. Account Suspension and Termination</h2>
                        <p>
                            You may stop using SmartNotes and request deletion
                            of your account through the account deletion
                            options provided in the application or through
                            our account deletion webpage.
                        </p>
                        <p>
                            We may suspend or restrict access to an account
                            where we reasonably believe that:
                        </p>
                        <ul>
                            <li>
                                The user has violated these Terms.
                            </li>
                            <li>
                                The account is being used for fraudulent or
                                unlawful activities.
                            </li>
                            <li>
                                The account poses a security risk to
                                SmartNotes or other users.
                            </li>
                        </ul>
                        <p>
                            When an account is deleted, associated account
                            information and user content will be handled in
                            accordance with our Privacy Policy and applicable
                            legal requirements.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>10. Service Availability and Changes</h2>
                        <p>
                            We aim to keep SmartNotes available and
                            functioning reliably. However, we do not
                            guarantee uninterrupted access to the platform.
                        </p>
                        <p>
                            Temporary interruptions may occur because of
                            maintenance, technical problems, third-party
                            service failures, internet connectivity issues,
                            or circumstances beyond our reasonable control.
                        </p>
                        <p>
                            We may update, modify, or discontinue parts of
                            SmartNotes when necessary.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>11. Limitation of Liability</h2>
                        <p>
                            To the extent permitted by applicable law,
                            SmartNotes will not be responsible for indirect,
                            incidental, special, or consequential losses
                            arising from your use of, or inability to use,
                            the service.
                        </p>
                        <p>
                            This includes losses arising from reliance on
                            inaccurate AI-generated content, temporary
                            service interruptions, or issues caused by
                            third-party platforms.
                        </p>
                        <p>
                            Nothing in these Terms excludes or limits
                            liability that cannot legally be excluded or
                            limited under applicable law.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>12. Privacy and Data Protection</h2>
                        <p>
                            Your use of SmartNotes is also governed by our
                            Privacy Policy, which explains how we collect,
                            use, store, and protect personal information.
                        </p>
                        <p>
                            By using SmartNotes, you acknowledge that your
                            information will be handled as described in
                            that policy.
                        </p>
                    </section>

                    <section className={styles.section}>
                        <h2>13. Changes to These Terms</h2>
                        <p>
                            We may update these Terms and Conditions from
                            time to time to reflect changes in our services,
                            business practices, or legal obligations.
                        </p>
                        <p>
                            When changes are made, the updated version will
                            be published on this page with a revised
                            Last Updated date.
                        </p>
                            Your continued use of SmartNotes after updated
                            Terms become effective constitutes acceptance
                            of the revised Terms, to the extent permitted
                            by applicable law.
                    </section>

                    <section className={styles.section}>
                        <h2>14. Governing Law</h2>
                        <p>
                            These Terms shall be interpreted in accordance
                            with the laws of the Federal Republic of Nigeria,
                            subject to any mandatory consumer protection
                            rights or other legal requirements that apply
                            to you.
                        </p>
                        <p>
                            Any disputes arising from your use of SmartNotes
                            shall be handled by the courts or other
                            appropriate dispute resolution bodies with
                            jurisdiction under applicable law.
                        </p>
                    </section>

                    <section className={`${styles.section} ${styles.contactSection}`}>
                        <h2>15. Contact Us</h2>
                        <p>
                            If you have questions, concerns, or requests
                            regarding these Terms and Conditions, you can
                            contact us using the details below:
                        </p>

                        <div className={styles.contactBox}>
                            <span className={styles.contactLabel}>
                                SmartNotes Support
                            </span>
                            <a href="mailto:isaacharu17@gmail.com">
                                isaacharu17@gmail.com
                            </a>
                        </div>
                    </section>

                    <div className={styles.closing}>
                        Thank you for using SmartNotes.
                    </div>

                </article>
            </main>

            <Footer />
        </>
    );
};

export default Terms_Conditions;
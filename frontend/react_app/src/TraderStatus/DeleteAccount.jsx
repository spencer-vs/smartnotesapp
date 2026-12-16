import React, { useContext, useState } from "react";
import { Link } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import api from "../api/axios";
import NHeader from "../Home/NHeader";
import Footer from "../ui/Footer";
import styles from "./styles/DeleteAccount.module.css";

const DeleteAccount = () => {
    const { auth, logout } = useContext(AuthContext);

    const [showConfirmation, setShowConfirmation] = useState(false);
    const [currentPassword, setCurrentPassword] = useState("");
    const [deleting, setDeleting] = useState(false);
    const [error, setError] = useState("");
    const [deleted, setDeleted] = useState(false);

    const openConfirmation = () => {
        setError("");
        setCurrentPassword("");
        setShowConfirmation(true);
    };

    const closeConfirmation = () => {
        if (deleting) return;

        setShowConfirmation(false);
        setCurrentPassword("");
        setError("");
    };

    const handleDeleteAccount = async () => {
        if (!currentPassword.trim()) {
            setError("Please enter your current password.");
            return;
        }

        try {
            setDeleting(true);
            setError("");

            await api.delete("/auth/user/", {
                data: {
                    current_password: currentPassword
                }
            });

            setShowConfirmation(false);
            setCurrentPassword("");

            setDeleted(true);
            logout();

        } catch (err) {
            console.error(
                "Account deletion failed:",
                err.response?.data || err
            );

            setError(
                err.response?.data?.detail ||
                "We could not delete your account. Please try again."
            );

        } finally {
            setDeleting(false);
        }
    };

    return (
        <>
            <NHeader />

            <main className={styles.page}>
                <div className={styles.container}>

                    {!auth.loading && !auth.isAuthenticated ? (

                        <div className={styles.card}>
                            <div className={styles.icon}>🔐</div>

                            <h1>Account Deletion</h1>

                            <p>
                                To protect your account, you must sign in
                                before submitting an account deletion request.
                            </p>

                            <div className={styles.actions}>
                                <Link to="/login" className={styles.primaryButton}>
                                    Sign In
                                </Link>

                                <Link to="/signup" className={styles.secondaryButton}>
                                    Create Account
                                </Link>
                            </div>
                        </div>

                    ) : deleted ? (

                        <div className={styles.card}>
                            <div className={styles.successIcon}>✓</div>

                            <h1>Account Deleted Successfully</h1>

                            <p>
                                Your SmartNotes account has been successfully
                                deleted. Your associated account information
                                and content will be handled according to our
                                Privacy Policy.
                            </p>

                            <Link to="/" className={styles.primaryButton}>
                                Return Home
                            </Link>
                        </div>

                    ) : auth.loading ? (

                        <div className={styles.card}>
                            <p>Checking your account...</p>
                        </div>

                    ) : (

                        <div className={styles.card}>
                            <div className={styles.warningIcon}>!</div>

                            <h1>Delete Your SmartNotes Account</h1>

                            <p className={styles.introduction}>
                                We're sorry to see you go. You can permanently
                                delete your SmartNotes account using the
                                button below.
                            </p>

                            <div className={styles.information}>
                                <h2>What happens when you delete your account?</h2>

                                <ul>
                                    <li>
                                        Your SmartNotes profile and associated
                                        personal information will be deleted.
                                    </li>

                                    <li>
                                        Your saved notes and transcripts will
                                        be deleted.
                                    </li>

                                    <li>
                                        Your quizzes and quiz results will
                                        be deleted.
                                    </li>

                                    <li>
                                        Your tasks and timetables will be deleted.
                                    </li>

                                    <li>
                                        You will lose access to your SmartNotes
                                        account and its associated content.
                                    </li>
                                </ul>
                            </div>

                            <div className={styles.notice}>
                                <strong>Important:</strong> Account deletion
                                is permanent and cannot be undone. Please
                                ensure that you have saved anything you wish
                                to keep before proceeding.
                            </div>

                            <p className={styles.privacyText}>
                                For more information about how your data is
                                handled, please read our{" "}
                                <Link to="/privacy-policy">
                                    Privacy Policy
                                </Link>.
                            </p>

                            <button
                                className={styles.deleteButton}
                                onClick={openConfirmation}
                                disabled={deleting}
                            >
                                Delete My Account
                            </button>

                            {showConfirmation && (
                                <div className={styles.overlay}>
                                    <div className={styles.confirmation}>
                                        <h2>Confirm Account Deletion</h2>

                                        <p>
                                            Are you absolutely sure you want
                                            to permanently delete your
                                            SmartNotes account?
                                        </p>

                                        <p>
                                            For security, please enter your
                                            current password to continue.
                                        </p>

                                        <input
                                            type="password"
                                            value={currentPassword}
                                            onChange={(e) => {
                                                setCurrentPassword(e.target.value);
                                                setError("");
                                            }}
                                            placeholder="Enter your current password"
                                            autoComplete="current-password"
                                            disabled={deleting}
                                            style={{
                                                width: "100%",
                                                padding: "12px",
                                                marginTop: "10px",
                                                marginBottom: "15px",
                                                boxSizing: "border-box",
                                                border: "1px solid #ccc",
                                                borderRadius: "6px",
                                                fontSize: "15px"
                                            }}
                                        />

                                        {error && (
                                            <div className={styles.error}>
                                                {error}
                                            </div>
                                        )}

                                        <div className={styles.confirmationActions}>
                                            <button
                                                className={styles.cancelButton}
                                                onClick={closeConfirmation}
                                                disabled={deleting}
                                            >
                                                Cancel
                                            </button>

                                            <button
                                                className={styles.confirmDeleteButton}
                                                onClick={handleDeleteAccount}
                                                disabled={deleting}
                                            >
                                                {deleting
                                                    ? "Deleting..."
                                                    : "Yes, Delete Account"}
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                    )}

                </div>
            </main>

            <Footer />
        </>
    );
};

export default DeleteAccount;




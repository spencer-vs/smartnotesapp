
import React, { useState, useContext } from 'react';
import styles from "./NHeader.module.css";
import { NavLink, useNavigate } from 'react-router-dom';
import { AuthContext } from "../context/AuthContext";
import { FaUser } from "react-icons/fa";
import { Link } from "react-router-dom";


const NHeader = () => {
  const { auth, logout } = useContext(AuthContext);
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  
  
  const handleLogout = () => {
    logout();
    navigate("/");
  };
  const toggleMenu = () => {
    setMenuOpen(!menuOpen);
  };


  return (
    <>
   

    
    
    <div className={styles.header}>
  {/* Top bar */}
  <div className={styles.topBar}>

  <div className={styles.leftSide}>
        {auth.isAuthenticated && (
        <>
        {/* <span className={styles.username}>
          Hi, {auth.user?.username}
        </span> */}
       
          <div className={`${styles.hamburger} ${menuOpen ? styles.open : ""}`} onClick={toggleMenu} aria-label='Toggle menu'>
         <span></span>
         <span></span>
         <span></span>
      </div>
        </>
      )}
    
    </div>  
    <Link to="/profile" className={styles.profileButton}>
              <FaUser />
              </Link>
              
    <div className={styles.rightside}>
       
    <button className={styles.logout} onClick={handleLogout}>
              Logout
    </button>
    </div>
  </div>
  {/* FULLSCREEN MENU */}
  
  <div  className={`${styles.menuOverlay} ${menuOpen ? styles.open : ""}`}>
    <ul className={styles.menuLinks}>
      {auth.isAuthenticated ? (
                  <>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Home</NavLink></li>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/display_task/" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Tasks</NavLink></li>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/lecturenotes" className={({ isActive }) =>
                                           `${styles.navLink} ${isActive ? styles.active : ''}`
                                            }>Audio</NavLink></li>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/tutorials" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Youtubes</NavLink></li>
                 <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/quizzes" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Quizzess</NavLink></li>
              </>
            ) : (
                  <>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/login" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Sign In</NavLink></li>
                <li className={styles.navItem}><NavLink onClick={toggleMenu} to="/signup" className={({ isActive }) =>
                           `${styles.navLink} ${isActive ? styles.active : ''}`
                            }>Sign Up</NavLink></li>
              
              </>
            )}
     
       
    </ul>


   
      
   
   


  </div>


    
</div>
</>
  );
};
export default NHeader;





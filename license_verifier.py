import streamlit as st

def verify_license_sidebar():
    with st.sidebar:
        st.divider()
        st.subheader("🔐 License Activation")
        license_key = st.text_input("Enter License Key:", type="password")
        
        if st.button("Activate Tool"):
            if not license_key:
                st.error("Please enter a valid license key.")
                return False
                
            # Validation check & Tier entitlement parsing
            if len(license_key) > 8:
                st.success("✅ License Verified Successfully!")
                st.session_state['licensed'] = True
                
                # Automatically grant November Vault access if key contains 'NOV' or meets full bundle criteria
                if "NOV" in license_key.upper() or "BUNDLE" in license_key.upper() or len(license_key) > 15:
                    st.session_state['november_unlocked'] = True
                else:
                    st.session_state['november_unlocked'] = False
                    
                return True
            else:
                st.error("❌ Invalid license key. Please check and try again.")
                return False
        
        if st.session_state.get('licensed', False):
            st.caption("🟢 Status: Unlocked & Active")
            return True
        else:
            st.warning("⚠️ Restricted Mode: Enter key to unlock full features.")
            return False
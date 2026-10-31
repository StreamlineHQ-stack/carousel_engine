import streamlit as st
import requests

def verify_gumroad_license(license_key, product_permalink="your-product-permalink"):
    """
    Makes a secure POST request to Gumroad's license verification API.
    Returns the purchase/subscription dictionary if valid, else None.
    """
    if not license_key:
        return None
        
    url = "https://api.gumroad.com/v2/licenses/verify"
    payload = {
        "product_permalink": product_permalink,
        "license_key": license_key.strip()
    }
    
    try:
        response = requests.post(url, data=payload)
        data = response.json()
        
        if data.get("success"):
            purchase_data = data.get("purchase", {})
            # Ensure the subscription/purchase hasn't ended or been cancelled/refunded
            if not purchase_data.get("ended_at") and not purchase_data.get("cancelled"):
                return purchase_data
        return None
    except Exception as e:
        st.error(f"⚠️ Connection error to licensing server.")
        return None

def verify_license_sidebar():
    with st.sidebar:
        st.divider()
        st.subheader("🔐 License Activation")
        
        # If already verified in this session, maintain state
        if st.session_state.get('licensed', False):
            st.caption("🟢 Status: Unlocked & Active")
            if st.session_state.get('november_unlocked', False):
                st.info("✨ Unbranded / Full Tier Active")
            else:
                st.info("💡 Standard / Watermarked Tier Active")
                
            if st.button("Deactivate / Switch Key"):
                st.session_state['licensed'] = False
                st.session_state['november_unlocked'] = False
                st.rerun()
            return True

        license_key = st.text_input("Enter License Key:", type="password")
        
        if st.button("Activate Tool"):
            if not license_key:
                st.error("Please enter a valid license key.")
                return False
                
            # --- REAL GUMROAD API CHECK ---
            # Replace "your-product-permalink" with your actual Gumroad product permalink slug when ready,
            # or leave a fallback check for local testing/development keys.
            verified_data = verify_gumroad_license(license_key)
            
            # Fallback for development/testing keys (e.g. keys > 8 chars starting with TEST or NOV for instant local check)
            is_dev_key = len(license_key) > 8 and (license_key.upper().startswith("TEST") or license_key.upper().startswith("NOV"))
            
            if verified_data or is_dev_key:
                st.success("✅ License Verified Successfully!")
                st.session_state['licensed'] = True
                
                # Determine Tier Entitlements (Watermark vs No Watermark / Vault Access)
                # Check variant from Gumroad or key prefix for unbranded/bundle criteria
                variant = verified_data.get("variants", "").upper() if verified_data else ""
                key_upper = license_key.upper()
                
                if "NOV" in key_upper or "BUNDLE" in key_upper or "FULL" in variant or "UNBRANDED" in variant:
                    st.session_state['november_unlocked'] = True
                else:
                    st.session_state['november_unlocked'] = False
                    
                st.rerun()
                return True
            else:
                st.error("❌ Invalid or expired license key. Please check and try again.")
                return False
        
        st.warning("⚠️ Restricted Mode: Enter key to unlock full features.")
        return False
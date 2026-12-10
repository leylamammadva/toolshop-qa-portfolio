# Test cases: Account, favourites and general UI (manual only)

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-UI-01 Update the profile

**Priority:** P2 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A signed-in customer

**Steps**

1. Open Profile.
2. Change the phone number and save.

**Expected result:** (to confirm during execution) A success message; the new value is shown after reload.

## TC-UI-02 Change the password in the browser

**Priority:** P2 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A signed-in customer

**Steps**

1. Open Profile.
2. Enter the current and a new password.
3. Save, sign out and sign in with the new password.

**Expected result:** (to confirm during execution) The new password works; the old one does not.

## TC-UI-03 Add and remove a favourite

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A signed-in customer

**Steps**

1. Open a product and press 'Add to favourites'.
2. Open Favourites.
3. Remove it.

**Expected result:** (to confirm during execution) The product appears and then disappears.

## TC-UI-04 Contact form

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Open Contact.
2. Submit the empty form.
3. Submit a valid message.

**Expected result:** (to confirm during execution) Validation messages, then a confirmation.

## TC-UI-05 Language switch

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Switch the language to German and back.

**Expected result:** (to confirm during execution) Labels change; the cart is kept.

## TC-UI-06 Responsive layout on a phone-sized screen

**Priority:** P3 · **Type:** Usability · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Set the viewport to 390 x 844.
2. Browse, search and open the cart.

**Expected result:** (to confirm during execution) Nothing overlaps; every action is reachable.

## TC-UI-07 Keyboard-only use of the login form

**Priority:** P3 · **Type:** Accessibility · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Reach the login form with Tab only.
2. Submit with Enter.

**Expected result:** (to confirm during execution) Focus order is logical; the focus is visible.

## TC-UI-08 Compare products

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Add two products to the comparison.
2. Open the comparison.

**Expected result:** (to confirm during execution) Both products are shown side by side.

## TC-UI-09 Product page with a missing image or description

**Priority:** P3 · **Type:** Exploratory · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Browse products and look for broken images or empty fields.

**Expected result:** (to confirm during execution) No broken image icons or empty sections.

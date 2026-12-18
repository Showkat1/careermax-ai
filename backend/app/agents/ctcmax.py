def analyze(current, offered, fixed=None, variable=0, target=None, currency="INR"):
    hike = (offered-current)/current*100
    fixed = fixed if fixed is not None else max(offered-variable, 0)
    target = target if target is not None else offered
    return {"agent":"CTCMax","currency":currency,"current_ctc_lpa":round(current,2),
      "offered_ctc_lpa":round(offered,2),"hike_percentage":round(hike,1),
      "offered_fixed_lpa":round(fixed,2),"offered_variable_lpa":round(variable,2),
      "fixed_share_percentage":round(fixed/offered*100,1) if offered else 0,
      "target_ctc_lpa":round(target,2),"gap_to_target_lpa":round(max(target-offered,0),2),
      "negotiation_guidance":["Ask for fixed pay and variable payout conditions in writing.",
      "Negotiate using role scope, relevant experience, and demonstrated skills.",
      "If fixed pay is below target, request a higher fixed component or a joining component."],
      "note":"Verify the package breakdown, benefits, deductions and bonus conditions. Figures use user-entered data, not market salary data."}

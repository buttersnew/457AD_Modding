#-*-coding:utf-8-*-
from header_common import *
from header_operations import *
from header_parties import *
from header_items import *
from header_skills import *
from header_triggers import *
from header_troops import *

from module_constants import *

from compiler import *
####################################################################################################################
#  Each trigger contains the following fields:
# 1) Check interval: How frequently this trigger will be checked
# 2) Delay interval: Time to wait before applying the consequences of the trigger
#    After its conditions have been evaluated as true.
# 3) Re-arm interval. How much time must pass after applying the consequences of the trigger for the trigger to become active again.
#    You can put the constant ti_once here to make sure that the trigger never becomes active again after it fires once.
# 4) Conditions block (list). This must be a valid operation block. See header_operations.py for reference.
#    Every time the trigger is checked, the conditions block will be executed.
#    If the conditions block returns true, the consequences block will be executed.
#    If the conditions block is empty, it is assumed that it always evaluates to true.
# 5) Consequences block (list). This must be a valid operation block. See header_operations.py for reference.
####################################################################################################################

# Some constants for use below
merchant_inventory_space = 30
num_merchandise_goods = 36



def _conquest_checks(quest):
    checks = [(check_quest_active, quest)]
    for center in dict(conquest_objectives)[quest]:
        checks.extend([
            (store_faction_of_party, ":owner", center),
            (eq, ":owner", "fac_player_supporters_faction"),
        ])
    return checks

triggers = [

#    (0,0,ti_once,[(troop_slot_eq, "trp_player", slot_troop_religion, 0),],[
#      (call_script, "script_add_notification_menu","mnu_religion_selection",0,0),
#    ]),

    #(0,0,ti_once,[ #madsci disable this because culture is chosen elsewhere
    #(troop_slot_eq, "trp_player", slot_troop_culture, 0),
    #],[
    #(call_script, "script_add_notification_menu","mnu_culture_selection",0,0),
    #]),

  (1.0, 0.0, 0.0, [
  (check_quest_active, "qst_track_down_bandits"),
  (neg|check_quest_failed, "qst_track_down_bandits"),
  (neg|check_quest_succeeded, "qst_track_down_bandits"),

  ],
   [
    (quest_get_slot, ":bandit_party", "qst_track_down_bandits", slot_quest_target_party),
	(try_begin),
		(party_is_active, ":bandit_party"),
		(store_faction_of_party, ":bandit_party_faction", ":bandit_party"),
		(neg|is_between, ":bandit_party_faction", kingdoms_begin, kingdoms_end), #ie, the party has not respawned as a non-bandit


		(assign, ":spot_range", 8),
		(try_begin),
			(is_currently_night),
			(assign, ":spot_range", 5),
		(try_end),

		(try_for_parties, ":party"),
			(gt, ":party", "p_spawn_points_end"),

			(store_faction_of_party, ":faction", ":party"),
			(is_between, ":faction", kingdoms_begin, kingdoms_end),


			(store_distance_to_party_from_party, ":distance", ":party", ":bandit_party"),
			(lt, ":distance", ":spot_range"),
			(try_begin),
				(eq, "$cheat_mode", 1),
				(str_store_party_name, s4, ":party"),
				#(display_message, "@{!}DEBUG -- Wanted bandits spotted by {s4}"),
			(try_end),

			(call_script, "script_get_closest_center", ":bandit_party"),
			(assign, ":nearest_center", reg0),
#			(try_begin),
#				(get_party_ai_current_behavior, ":behavior", ":party"),
#				(eq, ":behavior", ai_bhvr_attack_party),
#				(call_script, "script_add_log_entry",  logent_party_chases_wanted_bandits, ":party",  ":nearest_center", ":bandit_party", -1),
#			(else_try),
#				(eq, ":behavior", ai_bhvr_avoid_party),
#				(call_script, "script_add_log_entry",  logent_party_runs_from_wanted_bandits, ":party",  ":nearest_center", ":bandit_party", -1),
#			(else_try),
			(call_script, "script_add_log_entry",  logent_party_spots_wanted_bandits, ":party",  ":nearest_center", ":bandit_party", -1),
#			(try_end),
		(try_end),
	(else_try), #Party not found
		(display_message, "str_bandits_eliminated_by_another"),
        (call_script, "script_abort_quest", "qst_track_down_bandits", 0),
	(try_end),
   ]),


  (2.0, 0, 0, [(store_random_party_of_template, reg(2), "pt_prisoner_train_party"),
               (party_is_in_any_town,reg(2)),
               ],
              [(store_faction_of_party, ":faction_no", reg(2)),
               (call_script,"script_cf_select_random_walled_center_with_faction", ":faction_no", -1),
               (party_set_ai_behavior,reg(2),ai_bhvr_travel_to_party),
               (party_set_ai_object,reg(2),reg0),
               (party_set_flags, reg(2), pf_default_behavior, 0),
            ]),


  (4.0, 0, 0.0,
   [
     (eq, "$caravan_escort_state", 1), #cancel caravan_escort_state if caravan leaves the destination
     (assign, ":continue", 0),
     (try_begin),
       (neg|party_is_active, "$caravan_escort_party_id"),
       (assign, ":continue", 1),
     (else_try),
       (get_party_ai_object, ":ai_object", "$caravan_escort_party_id"),
       (neq, ":ai_object", "$caravan_escort_destination_town"),
       (assign, ":continue", 1),
     (try_end),
     (eq, ":continue", 1),
     ],
   [
     (assign, "$caravan_escort_state", 0),
     ]),


#Kingdom Parties
  (1.0, 0, 0.0, [],
   [(try_for_range, ":cur_kingdom", kingdoms_begin, kingdoms_end),
      (faction_slot_eq, ":cur_kingdom", slot_faction_state, sfs_active),
##      (neq, ":cur_kingdom", "fac_player_supporters_faction"),
##      (try_begin),
##        (store_random_in_range, ":random_no", 0, 100),
##        (lt, ":random_no", 10),
##        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_forager),
##      (try_end),
##      (try_begin),
##        (store_random_in_range, ":random_no", 0, 100),
##        (lt, ":random_no", 10),
##        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_scout),
##      (try_end),
##      (try_begin),
##        (store_random_in_range, ":random_no", 0, 100),
##        (lt, ":random_no", 10),
##        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_patrol),
##      (try_end),
##      (try_begin),
##        (store_random_in_range, ":random_no", 0, 100),
##        (lt, ":random_no", 10),
##        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_messenger),
##      (try_end),
      (try_begin),
        (store_random_in_range, ":random_no", 0, 100),
        (lt, ":random_no", 10),
        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_kingdom_caravan),
      (try_end),
##      (try_begin),
##        (store_random_in_range, ":random_no", 0, 100),
##        (lt, ":random_no", 10),
##        (call_script, "script_create_kingdom_party_if_below_limit", ":cur_kingdom", spt_prisoner_train),
##      (try_end),
    (try_end),
    ]),

###########################################################################
### Random Governer Quest triggers
###########################################################################

# Incriminate Loyal Advisor quest
  (0.2, 0.0, 0.0,
   [
       (check_quest_active, "qst_incriminate_loyal_commander"),
       (neg|check_quest_concluded, "qst_incriminate_loyal_commander"),
       (quest_slot_eq, "qst_incriminate_loyal_commander", slot_quest_current_state, 2),
       (quest_get_slot, ":quest_target_center", "qst_incriminate_loyal_commander", slot_quest_target_center),
       (quest_get_slot, ":quest_target_party", "qst_incriminate_loyal_commander", slot_quest_target_party),
       (try_begin),
         (neg|party_is_active, ":quest_target_party"),
         (quest_set_slot, "qst_incriminate_loyal_commander", slot_quest_current_state, 3),
         (call_script, "script_fail_quest", "qst_incriminate_loyal_commander"),
       (else_try),
	(gt, ":quest_target_party", 0), #madsci dont accidentally delete main party
         (party_is_in_town, ":quest_target_party", ":quest_target_center"),
         (call_script, "script_remove_hero_prisoners", ":quest_target_party"),
         (remove_party, ":quest_target_party"),
         (quest_set_slot, "qst_incriminate_loyal_commander", slot_quest_current_state, 3),
         (quest_get_slot, ":quest_object_troop", "qst_incriminate_loyal_commander", slot_quest_object_troop),
         (troop_set_slot, ":quest_object_troop", slot_troop_leaded_party, -1),
         (quest_get_slot, ":excluded_faction", "qst_incriminate_loyal_commander", slot_quest_target_faction),
         (call_script, "script_457_lord_choose_refuge", ":quest_object_troop", ":excluded_faction", 0),
         (assign, ":target_faction", reg0),
         (try_begin),
           (is_between, ":target_faction", npc_kingdoms_begin, npc_kingdoms_end),
           (call_script, "script_change_troop_faction", ":quest_object_troop", ":target_faction"),
         (else_try),
           (call_script, "script_457_lord_exile_no_refuge", ":quest_object_troop"),
         (try_end),
         (call_script, "script_succeed_quest", "qst_incriminate_loyal_commander"),
       (try_end),
    ],
   []
   ),
# Runaway Peasants quest
  (0.2, 0.0, 0.0,
   [
       (check_quest_active, "qst_bring_back_runaway_serfs"),
       (neg|check_quest_concluded, "qst_bring_back_runaway_serfs"),
       (quest_get_slot, ":quest_object_center", "qst_bring_back_runaway_serfs", slot_quest_object_center),
       (quest_get_slot, ":quest_target_center", "qst_bring_back_runaway_serfs", slot_quest_target_center),
       (try_begin),
         (party_is_active, "$qst_bring_back_runaway_serfs_party_1"),
         (try_begin),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_1", ":quest_target_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_1"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_fleed", 1),
         (else_try),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_1", ":quest_object_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_1"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_returned", 1),
         (else_try),
           (store_distance_to_party_from_party, ":cur_distance", "p_main_party", "$qst_bring_back_runaway_serfs_party_1"),
           (gt, ":cur_distance", 3),
           (party_set_ai_object, "$qst_bring_back_runaway_serfs_party_1", ":quest_target_center"),
         (try_end),
       (try_end),
       (try_begin),
         (party_is_active, "$qst_bring_back_runaway_serfs_party_2"),
         (try_begin),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_2", ":quest_target_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_2"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_fleed", 1),
         (else_try),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_2", ":quest_object_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_2"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_returned", 1),
         (else_try),
           (store_distance_to_party_from_party, ":cur_distance", "p_main_party", "$qst_bring_back_runaway_serfs_party_2"),
           (gt, ":cur_distance", 3),
           (party_set_ai_object, "$qst_bring_back_runaway_serfs_party_2", ":quest_target_center"),
         (try_end),
       (try_end),
       (try_begin),
         (party_is_active, "$qst_bring_back_runaway_serfs_party_3"),
         (try_begin),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_3", ":quest_target_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_3"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_fleed", 1),
         (else_try),
           (party_is_in_town, "$qst_bring_back_runaway_serfs_party_3", ":quest_object_center"),
           (remove_party, "$qst_bring_back_runaway_serfs_party_3"),
           (val_add, "$qst_bring_back_runaway_serfs_num_parties_returned", 1),
         (else_try),
           (store_distance_to_party_from_party, ":cur_distance", "p_main_party", "$qst_bring_back_runaway_serfs_party_3"),
           (gt, ":cur_distance", 3),
           (party_set_ai_object, "$qst_bring_back_runaway_serfs_party_3", ":quest_target_center"),
         (try_end),
       (try_end),
       (assign, ":sum_removed", "$qst_bring_back_runaway_serfs_num_parties_returned"),
       (val_add, ":sum_removed", "$qst_bring_back_runaway_serfs_num_parties_fleed"),
       (ge, ":sum_removed", 3),
       (try_begin),
         (ge, "$qst_bring_back_runaway_serfs_num_parties_returned", 3),
         (call_script, "script_succeed_quest", "qst_bring_back_runaway_serfs"),
       (else_try),
         (eq, "$qst_bring_back_runaway_serfs_num_parties_returned", 0),
         (call_script, "script_fail_quest", "qst_bring_back_runaway_serfs"),
       (else_try),
         (call_script, "script_conclude_quest", "qst_bring_back_runaway_serfs"),
       (try_end),
    ],
   []
   ),

# Follow Spy quest
  (0.5, 0.0, 0.0,
   [
       (check_quest_active, "qst_follow_spy"),
       (eq, "$qst_follow_spy_no_active_parties", 0),
       (quest_get_slot, ":quest_giver_center", "qst_follow_spy", slot_quest_giver_center),
       (quest_get_slot, ":quest_object_center", "qst_follow_spy", slot_quest_object_center),
       (assign, ":abort_meeting", 0),
       (try_begin),
         (this_or_next|ge, "$qst_follow_spy_run_away", 2),
         (this_or_next|neg|party_is_active, "$qst_follow_spy_spy_party"),
         (neg|party_is_active, "$qst_follow_spy_spy_partners_party"),
       (else_try),
         (eq, "$qst_follow_spy_meeting_state", 0),
         (store_distance_to_party_from_party, ":cur_distance", "p_main_party", "$qst_follow_spy_spy_party"),
         (try_begin),
           (assign, ":min_distance", 3),
           (try_begin),
             (is_currently_night),
             (assign, ":min_distance", 1),
           (try_end),
           (le, ":cur_distance", ":min_distance"),
           (store_distance_to_party_from_party, ":player_distance_to_quest_giver_center", "p_main_party", ":quest_giver_center"),
           (gt, ":player_distance_to_quest_giver_center", 1),
           (val_add, "$qst_follow_spy_run_away", 1),
           (try_begin),
             (eq, "$qst_follow_spy_run_away", 2),
             (assign, ":abort_meeting", 1),
             (display_message, "str_qst_follow_spy_noticed_you"),
           (try_end),
         (else_try),
           (store_distance_to_party_from_party, ":cur_distance", "$qst_follow_spy_spy_partners_party", "$qst_follow_spy_spy_party"),
           (le, ":cur_distance", 1),
           (party_attach_to_party, "$qst_follow_spy_spy_party", "$qst_follow_spy_spy_partners_party"),
           (assign, "$qst_follow_spy_meeting_state", 1),
           (assign, "$qst_follow_spy_meeting_counter", 0),
         (try_end),
       (else_try),
         (eq, "$qst_follow_spy_meeting_state", 1),
         (store_distance_to_party_from_party, ":cur_distance", "p_main_party", "$qst_follow_spy_spy_partners_party"),
         (try_begin),
           (le, ":cur_distance", 1),
           (party_detach, "$qst_follow_spy_spy_party"),
           (val_add, "$qst_follow_spy_run_away", 1),
           (try_begin),
             (eq, "$qst_follow_spy_run_away", 2),
             (assign, ":abort_meeting", 1),
             (display_message, "str_qst_follow_spy_noticed_you"),
           (try_end),
         (else_try),
           (val_add, "$qst_follow_spy_meeting_counter", 1),
           (gt, "$qst_follow_spy_meeting_counter", 4),
           (party_detach, "$qst_follow_spy_spy_party"),
           (assign, ":abort_meeting", 1),
           (assign, "$qst_follow_spy_meeting_state", 2),
         (try_end),
       (try_end),
       (try_begin),
         (eq, ":abort_meeting", 1),
         (party_set_ai_object, "$qst_follow_spy_spy_party", ":quest_giver_center"),

         (party_set_ai_object, "$qst_follow_spy_spy_partners_party", ":quest_object_center"),

         (party_set_ai_behavior, "$qst_follow_spy_spy_party", ai_bhvr_travel_to_party),
         (party_set_ai_behavior, "$qst_follow_spy_spy_partners_party", ai_bhvr_travel_to_party),
         (party_set_flags, "$qst_follow_spy_spy_party", pf_default_behavior, 0),
         (party_set_flags, "$qst_follow_spy_spy_partners_party", pf_default_behavior, 0),
       (try_end),
       (assign, ":num_active", 0),
       (try_begin),
         (party_is_active, "$qst_follow_spy_spy_party"),
         (val_add, ":num_active", 1),
         (party_is_in_town, "$qst_follow_spy_spy_party", ":quest_giver_center"),
         (remove_party, "$qst_follow_spy_spy_party"),
         (assign, "$qst_follow_spy_spy_back_in_town", 1),
         (val_sub, ":num_active", 1),
       (try_end),
       (try_begin),
         (party_is_active, "$qst_follow_spy_spy_partners_party"),
         (val_add, ":num_active", 1),
         (party_is_in_town, "$qst_follow_spy_spy_partners_party", ":quest_object_center"),
         (remove_party, "$qst_follow_spy_spy_partners_party"),
         (assign, "$qst_follow_spy_partner_back_in_town", 1),
         (val_sub, ":num_active", 1),
       (try_end),
       (try_begin),
         (eq, "$qst_follow_spy_partner_back_in_town",1),
         (eq, "$qst_follow_spy_spy_back_in_town",1),
         (call_script, "script_fail_quest", "qst_follow_spy"),
       (try_end),
       (try_begin),
         (eq, ":num_active", 0),
         (assign, "$qst_follow_spy_no_active_parties", 1),
         (party_count_prisoners_of_type, ":num_spies", "p_main_party", "trp_spy"),
         (party_count_prisoners_of_type, ":num_spy_partners", "p_main_party", "trp_spy_partner"),
         (gt, ":num_spies", 0),
         (gt, ":num_spy_partners", 0),
         (call_script, "script_succeed_quest", "qst_follow_spy"),
       (try_end),
    ],
   []
   ),
#########################################################################
# Random MERCHANT quest triggers
####################################
 # Apply interest to merchants guild debt  1% per week
  (24.0 * 7, 0.0, 0.0,
   [],
   [
       (val_mul,"$debt_to_merchants_guild",101),
       (val_div,"$debt_to_merchants_guild",100)
    ]
   ),

  (0.3, 0, 1.1, [
                 (check_quest_active, "qst_escort_merchant_caravan"),
                 (quest_get_slot, ":quest_target_party", "qst_escort_merchant_caravan", slot_quest_target_party),
                 (neg|party_is_active,":quest_target_party"),
                ],
                [
                 (call_script, "script_abort_quest", "qst_escort_merchant_caravan", 2),
                ]),

# Troublesome bandits
  (0.3, 0.0, 1.1, [(check_quest_active, "qst_troublesome_bandits"),
                   (neg|check_quest_failed, "qst_troublesome_bandits"),
                   (store_num_parties_destroyed, ":cur_eliminated", "pt_troublesome_bandits"),
                   (lt, "$qst_troublesome_bandits_eliminated", ":cur_eliminated"),
                   (store_num_parties_destroyed_by_player, ":cur_eliminated_by_player", "pt_troublesome_bandits"),
                   (eq, ":cur_eliminated_by_player", "$qst_troublesome_bandits_eliminated_by_player"),
                   ],
                  [(display_message, "str_bandits_eliminated_by_another"),
                   (call_script, "script_abort_quest", "qst_troublesome_bandits", 0),
                   ]),

  (0.3, 0.0, 1.1, [(check_quest_active, "qst_troublesome_bandits"),
                   (neg|check_quest_succeeded, "qst_troublesome_bandits"),
                   (store_num_parties_destroyed, ":cur_eliminated", "pt_troublesome_bandits"),
                   (lt, "$qst_troublesome_bandits_eliminated", ":cur_eliminated"),
                   (store_num_parties_destroyed_by_player, ":cur_eliminated_by_player", "pt_troublesome_bandits"),
                   (neq, ":cur_eliminated_by_player", "$qst_troublesome_bandits_eliminated_by_player"),
                   ],
                  [(call_script, "script_succeed_quest", "qst_troublesome_bandits"),]),

# Kidnapped girl:
   (1, 0, 0,
   [(check_quest_active, "qst_kidnapped_girl"),
    (quest_get_slot, ":quest_target_party", "qst_kidnapped_girl", slot_quest_target_party),
    (party_is_active, ":quest_target_party"),
    (party_is_in_any_town, ":quest_target_party"),
    (remove_party, ":quest_target_party"),
    ],
   []
   ),

#Process morale and determine personality clashes
      (24.5, 0, 0,
   [],[
        (assign, ":npcs_in_party", 0),
        (assign, ":grievance_divisor", 100),
        (try_for_range, ":npc1", companions_begin, companions_end),
            (main_party_has_troop, ":npc1"),
            (val_add, ":npcs_in_party", 1),
        (try_end),
        (val_sub, ":grievance_divisor", ":npcs_in_party"),
        (store_skill_level, ":persuasion_level", "skl_persuasion", "trp_player"),
        (val_clamp, ":persuasion_level", 0, skill_effective_cap_457 + 1),
	(val_clamp, ":persuasion_level", 1, 16),
        (val_add, ":grievance_divisor", ":persuasion_level"),
        (assign, reg7, ":grievance_divisor"),

        (try_begin), #scheduled personality clashes require at least 24hrs together
             (gt, "$personality_clash_after_24_hrs", 0),
             (eq, "$disable_npc_complaints", 0),
             (try_begin),
                  (troop_get_slot, ":other_npc", "$personality_clash_after_24_hrs", slot_troop_personalityclash_object),
		(gt, ":other_npc", 0),
                  (main_party_has_troop, "$personality_clash_after_24_hrs"),
                  (main_party_has_troop, ":other_npc"),
                  (assign, "$npc_with_personality_clash", "$personality_clash_after_24_hrs"),
             (try_end),
             (assign, "$personality_clash_after_24_hrs", 0),
        (try_end),

        (try_for_range, ":npc", companions_begin, companions_end),
            (try_begin),
              (troop_slot_eq, ":npc", slot_troop_turned_down_twice, 1),
              (store_random_in_range, ":rand", 0, 100),
              (lt, ":rand", 40),
              (troop_set_slot, ":npc", slot_troop_turned_down_twice, 0),
            (try_end),
            (try_begin),
                (troop_slot_eq, ":npc", slot_troop_met, 1),
                (troop_set_slot, ":npc", slot_troop_met_previously, 1),
            (try_end),

            (troop_get_slot, ":occupation", ":npc", slot_troop_occupation),
            (try_begin),
                (eq, ":occupation", slto_retirement),
                (troop_get_slot, ":renown_min", ":npc", slot_troop_return_renown),
                (troop_get_slot, ":player_renown", "trp_player", slot_troop_renown),
                (gt, ":player_renown", ":renown_min"),
              	(store_random_in_range, ":rand", 0, 100),
              	(lt, ":rand", 30),
                (troop_set_slot, ":npc", slot_troop_personalityclash_penalties, 0),
                (troop_set_slot, ":npc", slot_troop_morality_penalties, 0),
                (troop_set_slot, ":npc", slot_troop_occupation, 0),
            (try_end),

			(try_begin), #does npc's opponent pipe up?
				(troop_slot_ge, ":npc", slot_troop_days_on_mission, 5),
				(troop_slot_eq, ":npc", slot_troop_current_mission, npc_mission_kingsupport),
				(troop_get_slot, ":other_npc", ":npc", slot_troop_kingsupport_opponent),
				(gt, ":other_npc", 0),
				(troop_slot_eq, ":other_npc", slot_troop_kingsupport_objection_state, 0),
				(troop_set_slot, ":other_npc", slot_troop_kingsupport_objection_state, 1),
			(try_end),

			#Check for quitting
            (try_begin),
                (main_party_has_troop, ":npc"),

                (call_script, "script_dplmc_npc_morale", ":npc", 0), #SB : just the number
                (assign, ":npc_morale", reg0),

                (try_begin),
                    (lt, ":npc_morale", 20),
                    (store_random_in_range, ":random", 0, 100),
                    (val_add, ":npc_morale", ":random"),
                    (lt, ":npc_morale", 20),
                    (neq, "$disable_npc_complaints", 1), #SB : disable
                    (assign, "$npc_is_quitting", ":npc"),
                (try_end),

				#Reduce grievance over time (or augment, if party is overcrowded
                (troop_get_slot, ":grievance", ":npc", slot_troop_personalityclash_penalties),
                (val_mul, ":grievance", 90),
                (val_div, ":grievance", ":grievance_divisor"),
                (troop_set_slot, ":npc", slot_troop_personalityclash_penalties, ":grievance"),

                (troop_get_slot, ":grievance", ":npc", slot_troop_morality_penalties),
                (val_mul, ":grievance", 90),
                (val_div, ":grievance", ":grievance_divisor"),
                (troop_set_slot, ":npc", slot_troop_morality_penalties, ":grievance"),


				#Change personality grievance levels
                (try_begin),
                    (this_or_next|troop_slot_ge, ":npc", slot_troop_personalityclash_state, 1),
                        (eq, "$disable_npc_complaints", 1),
                    (troop_get_slot, ":object", ":npc", slot_troop_personalityclash_object),
		(gt, ":object", 0),
                    (main_party_has_troop, ":object"),
                    (call_script, "script_reduce_companion_morale_for_clash", ":npc", ":object", slot_troop_personalityclash_state),
                (try_end),
                (try_begin),
                    (this_or_next|troop_slot_ge, ":npc", slot_troop_personalityclash2_state, 1),
                        (eq, "$disable_npc_complaints", 1),
                    (troop_get_slot, ":object", ":npc", slot_troop_personalityclash2_object),
		(gt, ":object", 0),
                    (main_party_has_troop, ":object"),
                    (call_script, "script_reduce_companion_morale_for_clash", ":npc", ":object", slot_troop_personalityclash2_state),
                (try_end),
                (try_begin),
                    (this_or_next|troop_slot_ge, ":npc", slot_troop_personalitymatch_state, 1),
                        (eq, "$disable_npc_complaints", 1),
                    (troop_get_slot, ":object", ":npc", slot_troop_personalitymatch_object),
			(gt, ":object", 0),
                    (main_party_has_troop, ":object"),
                    (troop_get_slot, ":grievance", ":npc", slot_troop_personalityclash_penalties),
                    (val_mul, ":grievance", 9),
                    (val_div, ":grievance", 10),
                    (troop_set_slot, ":npc", slot_troop_personalityclash_penalties, ":grievance"),
                (try_end),

                (try_begin),
                    (eq, "$disable_npc_complaints", 0),
                    (eq, "$npc_with_personality_clash", 0),
                    (eq, "$npc_with_personality_clash_2", 0),
                    (eq, "$personality_clash_after_24_hrs", 0),
                    (troop_slot_eq, ":npc", slot_troop_personalityclash_state, 0),
                    (troop_get_slot, ":other_npc", ":npc", slot_troop_personalityclash_object),
			(gt, ":other_npc", 0),
                    (main_party_has_troop, ":other_npc"),
                    (assign, "$personality_clash_after_24_hrs", ":npc"),
                (try_end),

				#Personality clash 2 and personality match is triggered by battles
				(try_begin),
					(eq, "$npc_with_political_grievance", 0),

					(troop_slot_eq, ":npc", slot_troop_kingsupport_objection_state, 1),
					(assign, "$npc_with_political_grievance", ":npc"),
				(try_end),

			#main party does not have troop, and the troop is a companion
			(else_try),
				(neg|main_party_has_troop, ":npc"),
				(eq, ":occupation", slto_player_companion),

                (troop_get_slot, ":days_on_mission", ":npc", slot_troop_days_on_mission),

                (try_begin),
                    (gt, ":days_on_mission", 0),
                    (val_sub, ":days_on_mission", 1),
                    (troop_set_slot, ":npc", slot_troop_days_on_mission, ":days_on_mission"),
                (else_try),
                  (this_or_next|troop_slot_eq, ":npc", slot_troop_current_mission, dplmc_npc_mission_spy_request), #spy mission
                  (troop_slot_eq, ":npc", slot_troop_current_mission, dplmc_npc_mission_rescue_prisoner), #SB : rescue mission
                  (troop_slot_ge, ":npc", dplmc_slot_troop_mission_diplomacy, 1), #caught

                  (try_begin), #use hired blade for spy
                    (troop_slot_eq, ":npc", slot_troop_current_mission, dplmc_npc_mission_spy_request),
                    (troop_set_slot, "trp_hired_blade", slot_troop_mission_object, ":npc"),
                    (assign, "$npc_to_rejoin_party", "trp_hired_blade"),
                  (else_try), #use town walker
                    (troop_slot_eq, ":npc", slot_troop_current_mission, dplmc_npc_mission_rescue_prisoner),
                    (troop_get_slot, ":town_no", ":npc", slot_troop_town_with_contacts),
                    (store_random_in_range, ":slot_no", slot_center_walker_0_troop, slot_center_walker_0_troop + num_town_walkers),
                    (party_get_slot, ":walker_no", ":town_no", ":slot_no"),
                    (troop_set_slot, ":walker_no", slot_troop_mission_object, ":npc"),
                    (assign, "$npc_to_rejoin_party", ":walker_no"),
                  (try_end),
                ##diplomacy end
				(else_try),
					(troop_slot_ge, ":npc", slot_troop_current_mission, 1),

					#If the hero can join
					(this_or_next|neg|troop_slot_eq, ":npc", slot_troop_current_mission, npc_mission_rejoin_when_possible),
					(hero_can_join, "p_main_party"), #SB : fix this stupid bug

					(assign, "$npc_to_rejoin_party", ":npc"),
				(try_end),
            (try_end),
        (try_end),
    ]),

##diplomacy begin
  # Appoint chamberlain
   (24 , 0, 24 * 12,
   [],
   [
    (assign, ":has_fief", 0),
    (try_for_range, ":center_no", centers_begin, centers_end),
      (party_get_slot,  ":lord_troop_id", ":center_no", slot_town_lord),
      (eq, ":lord_troop_id", "trp_player"),
      (assign, ":has_fief", 1),
    (try_end),
    (eq, ":has_fief", 1),

    (assign, ":notification", 0),
    (try_begin),
      (eq, "$g_player_chamberlain", 0),
      (assign, ":notification", 1),
    (else_try),
      (neq, "$g_player_chamberlain", -1),
      (neq, "$g_player_chamberlain", "trp_dplmc_chamberlain"),
      (assign, ":notification", 1),
    (try_end),

    (try_begin),
      (eq, ":notification", 1),
      (call_script, "script_add_notification_menu", "mnu_dplmc_notification_appoint_chamberlain", 0, 0),
    (try_end),]
   ),

  # Appoint constable
   (24 , 0, 24 * 13,
   [],
   [
    (assign, ":has_fief", 0),
    (try_for_range, ":center_no", walled_centers_begin, walled_centers_end),
      (party_get_slot,  ":lord_troop_id", ":center_no", slot_town_lord),
      (eq, ":lord_troop_id", "trp_player"),
      (assign, ":has_fief", 1),
    (try_end),
    (eq, ":has_fief", 1),

    (try_begin), #debug
      (eq, "$cheat_mode", 1),
      (assign, reg0, "$g_player_constable"),
      #(display_message, "@{!}DEBUG : constable: {reg0}"),
    (try_end),

    (assign, ":notification", 0),
    (try_begin),
      (eq, "$g_player_constable", 0),
      (assign, ":notification", 1),
    (else_try),
      (neq, "$g_player_constable", -1),
      (neq, "$g_player_constable", "trp_dplmc_constable"),
      (assign, ":notification", 1),
    (try_end),

    (try_begin),
      (eq, ":notification", 1),
      (call_script, "script_add_notification_menu", "mnu_dplmc_notification_appoint_constable", 0, 0),
    (try_end),
    ]
   ),

  # Appoint chancellor
   (24 , 0, 24 * 14,
   [],
   [
   (assign, ":has_fief", 0),
    (try_for_range, ":center_no", towns_begin, towns_end),
      (party_get_slot,  ":lord_troop_id", ":center_no", slot_town_lord),
      (eq, ":lord_troop_id", "trp_player"),
      (assign, ":has_fief", 1),
    (try_end),
    (eq, ":has_fief", 1),

    (try_begin), #debug
      (eq, "$cheat_mode", 1),
      (assign, reg0, "$g_player_chancellor"),
      #(display_message, "@{!}DEBUG : chancellor: {reg0}"),
    (try_end),

    (assign, ":notification", 0),
    (try_begin),
      (eq, "$g_player_chancellor", 0),
      (assign, ":notification", 1),
    (else_try),
      (neq, "$g_player_chancellor", -1),
      (neq, "$g_player_chancellor", "trp_dplmc_chancellor"),
      (assign, ":notification", 1),
    (try_end),

    (try_begin),
      (eq, ":notification", 1),
      (call_script, "script_add_notification_menu", "mnu_dplmc_notification_appoint_chancellor", 0, 0),
    (try_end),
    ]),

  (0.1, 0.5, 0, [(map_free,0),(eq,"$g_move_fast", 1)], [(assign,"$g_move_fast", 0)]),

##diplomacy end

#new triggers so cool!

  (24, 0, 0, [(eq, "$g_empieza_asedio", 1),], ####siege warfare, player lose money each day while siege. Sieges are expensive.
    [
      (store_troop_gold,":money","trp_player"),
      (try_begin),
        (ge,":money",100),
        (troop_remove_gold, "trp_player", 100),
        (display_message,"@Each day of the siege, you need to cover a number of expenses. You pay for rewards, digging latrines, cleaning stables, buying and bringing water and food, cooking, entertaining the troops...", 0xFF0000),
        (store_random_in_range,":chance",1,10),
        (try_begin),
          (le,":chance",4),
          (call_script, "script_change_player_party_morale", -1),
        (try_end),
      (else_try),
        (display_message,"@You do not have money to cover the basic expenses of a siege. This greatly undermines morale.", 0xFF0000),
        (call_script, "script_change_player_party_morale", -5),
      (try_end),
  ]),

#titles and ranks
(24, 0, ti_once, [ 
  (neq, "$player_has_homage", 0),
  (this_or_next|eq, "$players_kingdom", "fac_kingdom_1"),
  (eq, "$players_kingdom", "fac_kingdom_2"),

  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_1_lord", "trp_player"),
  (assign, ":relation_1", reg0),
  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_2_lord", "trp_player"),
  (assign, ":relation_2", reg0),

  (this_or_next|ge, ":relation_1", 15),
  (ge, ":relation_2", 15),
],
[(jump_to_menu, "mnu_promotion_clarissimus"),]),

(24, 0, ti_once, [ 
  (neq, "$player_has_homage", 0),
  (this_or_next|eq, "$players_kingdom", "fac_kingdom_1"),
  (eq, "$players_kingdom", "fac_kingdom_2"),
  (troop_get_slot, ":rank", "trp_player", slot_troop_honorary_title),
  (eq, ":rank", ht_clarissimus), #must have previous title

  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_1_lord", "trp_player"),
  (assign, ":relation_1", reg0),
  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_2_lord", "trp_player"),
  (assign, ":relation_2", reg0),

  (this_or_next|ge, ":relation_1", 30),
  (ge, ":relation_2", 30),
],
[(jump_to_menu, "mnu_promotion_spectabilis"),]),


(24, 0, ti_once, [ 
  (neq, "$player_has_homage", 0),
  (this_or_next|eq, "$players_kingdom", "fac_kingdom_1"),
  (eq, "$players_kingdom", "fac_kingdom_2"),
  (troop_get_slot, ":rank", "trp_player", slot_troop_honorary_title),
  (eq, ":rank", ht_spectabilis), #must have previous title

  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_1_lord", "trp_player"),
  (assign, ":relation_1", reg0),
  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_2_lord", "trp_player"),
  (assign, ":relation_2", reg0),

  (this_or_next|ge, ":relation_1", 45),
  (ge, ":relation_2", 45),
],
[(jump_to_menu, "mnu_promotion_illustris"),]),

(24, 0, ti_once, [ 
  (neq, "$player_has_homage", 0),
  (this_or_next|eq, "$players_kingdom", "fac_kingdom_1"),
  (eq, "$players_kingdom", "fac_kingdom_2"),
  (troop_get_slot, ":rank", "trp_player", slot_troop_honorary_title),
  (eq, ":rank", ht_illustris), #must have previous title
  (troop_get_slot, ":rank", "trp_player", slot_troop_military_title),
  (neq, ":rank", mt_officiorum), #cant already have the rank
  
  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_1_lord", "trp_player"),
  (assign, ":relation_1", reg0),
  (call_script, "script_troop_get_relation_with_troop", "trp_kingdom_2_lord", "trp_player"),
  (assign, ":relation_2", reg0),

  (this_or_next|ge, ":relation_1", 50),
  (ge, ":relation_2", 50),
],
[(jump_to_menu, "mnu_promotion_officorum"),]),


(168,0,ti_once,[
(neg|faction_slot_eq, "fac_kingdom_9", slot_faction_state, sfs_active),
(faction_slot_eq, "fac_kingdom_1", slot_faction_state, sfs_active),],[ #majorian gains claims on vandal, visigoth, suebi territory after conquering burgundians
  #towns - primarily focuses on areas that he did conquer or try to conquer
  (party_set_slot, "p_town_17", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims carthage
  (party_set_slot, "p_town_23", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims bracara
  (party_set_slot, "p_town_25", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims emerita augusta
  (party_set_slot, "p_town_35", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims hippo
  (party_set_slot, "p_town_40", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims tarraco
  (party_set_slot, "p_town_49", slot_center_ex_faction, "fac_kingdom_1"), #WRE Claims Leptis Magna

  (party_set_slot, "p_castle_4", slot_center_ex_faction, "fac_kingdom_1"),
  (party_set_slot, "p_castle_8", slot_center_ex_faction, "fac_kingdom_1"),
  (party_set_slot, "p_castle_22", slot_center_ex_faction, "fac_kingdom_1"),
  (party_set_slot, "p_castle_40", slot_center_ex_faction, "fac_kingdom_1"),
  (party_set_slot, "p_castle_55", slot_center_ex_faction, "fac_kingdom_1"),
  (party_set_slot, "p_castle_116", slot_center_ex_faction, "fac_kingdom_1"),

	(try_begin),
	(faction_slot_eq, "fac_kingdom_3", slot_faction_state, sfs_active),
        (store_relation, ":reln", "fac_kingdom_1", "fac_kingdom_3"),
        (ge, ":reln", 0),
	(call_script, "script_diplomacy_start_war_between_kingdoms", "fac_kingdom_1", "fac_kingdom_3", 0), #declares war
	(try_end),
]),

(24, 0, ti_once, [  
    # (store_character_level, ":level", "trp_player"),
  (troop_slot_ge, "trp_player", slot_troop_renown, 100),
  (store_relation, ":players_religion_relation", "fac_roman_pagans", "fac_player_faction"),
  (gt, ":players_religion_relation", 30), #positive relations
  (eq, "$roman_pagan_quest_started", 1),
  (neg|check_quest_active, "qst_roman_pagan_quest"),
  (eq, "$g_player_faith", 6),], #must be roman pagan
[(jump_to_menu, "mnu_mithras_messenger"),]),

(24,0,ti_once,[(store_character_level, ":level", "trp_player"),(ge, ":level", 10),(eq, "$g_player_faith", 5),],[ #unique germanic pagan location
  (enable_party, "p_donar_forest"),
]),

(24,0,ti_once,[(eq, "$g_player_faith", 1),],[ #unique arian location
  (enable_party, "p_vidigoias_grave"),
]),

(24,0,22,[(eq,"$prayer",1)],[
    (assign, "$prayer", 0),    
]),

(24,0,22,[(eq,"$memorial_performed",1)],[
    (assign, "$memorial_performed", 0),    
]),

(24,0,22,[],[
    (try_begin),
        (troop_clear_inventory, "trp_old_palace_farmer"),
        (troop_add_items,"trp_old_palace_farmer", "itm_cabbages",30),
    (try_end),   
]),

#triggers every 12 days
(12*24,0,24,[(faction_slot_eq, "fac_kingdom_8", slot_faction_state, sfs_active),],[ #checks if the suebi are still alive
    (store_faction_of_party, ":town_23_faction", "p_town_23"), #now to check to town
    (try_begin),
      (eq, ":town_23_faction", "fac_kingdom_8"),
      (set_spawn_radius, 8),
      (try_for_range, ":unused", 0, 4), # number of invaders to spawn + 1, roughly 200 days
        (spawn_around_party, "p_town_23", "pt_gallaecian_rebels"),
      (try_end),  
      (display_message, "@Gallaecians revolt against oppressive Suebi rule!", color_bad_news),
    (try_end),
]),

#religion related stat increases for faith
(24,0,ti_once,[
  (gt,"$piety",40), #high piety
  (eq,"$g_faith_stat_increase",0),
],[
  (troop_get_slot, ":player_religion", "trp_player", slot_troop_religion),
  (try_begin),
    (this_or_next|eq, ":player_religion", slot_religion_christian_chalcedonian), #christians all share the same buff
    (this_or_next|eq, ":player_religion", slot_religion_christian_arian),
    (this_or_next|eq, ":player_religion", slot_religion_christian_miaphysite),
    (this_or_next|eq, ":player_religion", slot_religion_christian_nestorian),
    (eq, ":player_religion", slot_religion_christian_donatist),
    (troop_raise_attribute, "trp_player",ca_intelligence,1),
    (troop_raise_attribute, "trp_player",ca_charisma,1),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 1, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_paganism), #Germanic paganism
    (eq,"$g_paganism_dedication",1),
    (troop_raise_attribute, "trp_player",ca_strength,2),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 2, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_paganism), #Celtic paganism
    (eq,"$g_paganism_dedication",2),
    (troop_raise_attribute, "trp_player",ca_strength,1),
    (troop_raise_attribute, "trp_player",ca_agility,1),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 3, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_paganism), #Steppe paganism/Shamanism
    (eq,"$g_paganism_dedication",3),
    (troop_raise_attribute, "trp_player",ca_agility,2),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 4, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_christian_arian),
    (troop_raise_attribute, "trp_player",ca_intelligence,1),
    (troop_raise_attribute, "trp_player",ca_charisma,1),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 5, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (this_or_next|eq, ":player_religion", slot_religion_zoroastrianism), #zoroastrianism
    (eq, ":player_religion", slot_religion_zurvanism), 
    (eq,"$g_paganism_dedication",1),
    (troop_raise_attribute, "trp_player",ca_strength,1),
    (troop_raise_attribute, "trp_player",ca_intelligence,1),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 6, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_roman_paganism), #Roman paganism
    (eq,"$g_paganism_roman_dedication",1),
    (troop_raise_attribute, "trp_player",ca_intelligence,2), #le intellectual big brain reddit
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 7, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
    (eq, ":player_religion", slot_religion_roman_paganism), #Egyptian paganism
    (eq,"$g_paganism_roman_dedication",2),
    (troop_raise_attribute, "trp_player",ca_strength,1),
    (troop_raise_attribute, "trp_player",ca_charisma,1),
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 8, 0),
    (assign,"$g_faith_stat_increase",1),
  (else_try),
  (try_end)
]),

(24*14,0,ti_once,[ #enables asturis ruins
  (ge, "$g_severinus_quest", 2),
],[
  (enable_party, "p_sq_asturis_2"),
]),

#nero larper events
(24*5,0,ti_once,[ #becoming a beggar in Rome
  (neg|check_quest_active,"qst_nero_larper_quest"),
  (quest_slot_eq,"qst_nero_larper_quest",slot_quest_current_state, 2),
],[
  (assign, "$g_nero_quest", 3),
  (quest_set_slot, "qst_nero_larper_quest", slot_quest_current_state, 6),
]),

(24*5,0,ti_once,[ #storming the palace
  (neg|check_quest_active,"qst_nero_larper_quest"),
  (quest_slot_eq,"qst_nero_larper_quest",slot_quest_current_state, 3),
],[
	(try_begin),
	(eq, "$g_infinite_camping", 0),
  	(neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
  	(call_script, "script_add_notification_menu", "mnu_457_campaign_event", 9, 0),
	(try_end),
	(display_log_message, "@A man claiming to be Nero stormed the Domus Augusti in Rome, with a small group of supporters. During a scuffle with the Palatini, he was struck down and killed..."),
  (quest_set_slot,"qst_nero_larper_quest",slot_quest_current_state, 5),
  (troop_set_slot, "trp_nero_larper", slot_troop_occupation, dplmc_slto_dead),
]),

(24*5,0,ti_once,[ #leading armed rebellion
  (neg|check_quest_active,"qst_nero_larper_quest"),
  (quest_slot_eq,"qst_nero_larper_quest",slot_quest_current_state, 4),
],[
	(try_begin),
	(eq, "$g_infinite_camping", 0),
  	(neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
  	(call_script, "script_add_notification_menu", "mnu_457_campaign_event", 10, 0),
	(try_end),
	(display_log_message, "@A man claiming to Nero has hired an army and marched on Rome!"),
  (set_spawn_radius, 4),
  (spawn_around_party, "p_town_8", "pt_nero_rebel_army"),
  (quest_set_slot, "qst_nero_larper_quest", slot_quest_target_party, reg0),
  (quest_set_slot,"qst_nero_larper_quest",slot_quest_current_state, 5),
  (assign, "$nero_army_spawned", 1),
]),

(24*7,0,ti_once,[ #leading armed rebellion
  (neg|check_quest_active,"qst_agrippinus_quest"),
  (quest_slot_eq,"qst_agrippinus_quest",slot_quest_current_state, 11),
],[
	(try_begin),
	(eq, "$g_infinite_camping", 0),
	(neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
  	(call_script, "script_add_notification_menu", "mnu_457_campaign_event", 11, 0),
	(try_end),
	(display_log_message, "@The former Magister Militum Per Gallias, Agrippinus has risen up after a failed capture by Majorian!"),
  (spawn_around_party, "p_town_8", "pt_agrippinus_rebel_army"),
]),

(24*7,0,ti_once,[ #escapes trial
	(neg|check_quest_active,"qst_agrippinus_quest"),
  	(quest_slot_eq,"qst_agrippinus_quest",slot_quest_current_state, 12),
],[
	(try_begin),
	(eq, "$g_infinite_camping", 0),
	(neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
	(call_script, "script_add_notification_menu", "mnu_457_campaign_event", 12, 0),
	(try_end),
	(display_log_message, "@Agrippinus has been found guilty of treason and was sentenced to death in Rome, however he was able to escape."),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_gaul"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 13, 0),
    (call_script, "script_end_quest", "qst_conquest_gaul"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 250),
    (troop_add_item, "trp_player", "itm_caesar_gladius", 0), #gets special gladius
    (troop_add_gold, "trp_player", 50000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_hispania"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 14, 0),
    (call_script, "script_end_quest", "qst_conquest_hispania"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 200),
    (troop_add_gold, "trp_player", 50000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_africa"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 15, 0),
    (call_script, "script_end_quest", "qst_conquest_africa"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 200),
    (troop_add_gold, "trp_player", 50000),
]),

(24,0,ti_once, _conquest_checks("qst_unite_britannia"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 16, 0),
    (call_script, "script_end_quest", "qst_unite_britannia"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 220),
    (troop_add_item, "trp_player", "itm_excalibur", 0), #gets special sword
    (troop_add_item, "trp_player", "itm_arthur_shield", 0), #gets special shield
    (troop_add_gold, "trp_player", 30000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_suebi"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 17, 0),
    (call_script, "script_end_quest", "qst_conquest_suebi"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 150),
    (troop_add_gold, "trp_player", 10000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_northern_gaul"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 18, 0),
    (call_script, "script_end_quest", "qst_conquest_northern_gaul"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 150),
    (troop_add_gold, "trp_player", 10000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_ripuari"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 19, 0),
    (call_script, "script_end_quest", "qst_conquest_ripuari"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 100),
    (troop_add_gold, "trp_player", 8000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_saxons"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 20, 0),
    (call_script, "script_end_quest", "qst_conquest_saxons"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 150),
    (troop_add_gold, "trp_player", 12000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_alemmani"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 21, 0),
    (call_script, "script_end_quest", "qst_conquest_alemmani"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 150),
    (troop_add_gold, "trp_player", 10000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_mauri"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 22, 0),
    (call_script, "script_end_quest", "qst_conquest_mauri"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 150),
    (troop_add_gold, "trp_player", 12000),
]),

(24,0,ti_once, _conquest_checks("qst_conquest_sicily"),[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 23, 0),
    (call_script, "script_end_quest", "qst_conquest_sicily"), #ends the quest
    (call_script, "script_change_troop_renown", "trp_player", 50),
    (troop_add_gold, "trp_player", 5000),
]),

(24,0,ti_once,[
    (eq, "$jugador_rey", 9),
    (store_faction_of_party, ":town_12_faction", "p_town_12"),#player must conquer apahida as the huns to get special reward
    (eq, ":town_12_faction", "fac_player_supporters_faction"),
],[
    (call_script, "script_add_notification_menu", "mnu_hun_messenger", 0, 0),
    (troop_add_gold, "trp_player", 10000),
]),

(24*7,0,ti_once,[
  (neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
    (eq, "$unique_sword_crafted", 2),
],[
    (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 24, 0),
    (assign, "$unique_sword_crafted", 3),
    (troop_add_item, "trp_player", "itm_nagelring", 0),
]),
#+freelancer start

(72,0,ti_once,[
  (neg|party_slot_eq, "p_main_party", slot_party_on_water, 1), #madsci a messenger doesnt appear if the player is sea traveling
  (faction_slot_eq, "fac_player_supporters_faction", slot_faction_state, sfs_active), # player faction is active
  (faction_slot_eq, "fac_player_supporters_faction", slot_faction_leader, "trp_player"), # player is king
  (eq, "$players_kingdom", "fac_player_supporters_faction"),
  (eq,"$basilius_interaction",3), #basilius will join the player
  (neg|troop_slot_eq, "trp_knight_bagadua_1", slot_troop_occupation, dplmc_slto_dead),
],[
    (jump_to_menu, "mnu_recruit_bagadua_lord"),
]),

# Active service must always have a valid employer; never use a stale enemy party as captor.
    (0.0, 0, 0, [
      (eq, "$freelancer_state", 1),
      (eq, "$g_457_service_return", 0),
      (neq, "$g_457_siege_auto_mode", 2),
      (this_or_next|le, "$enlisted_party", 0),
      (neg|party_is_active, "$enlisted_party"),
    ], [(call_script, "script_457_freelance_lost_party")]),

    # Road parties can disappear normally, change owner, or have a recycled party id.
    (0.0, 0, 0, [
      (eq, "$freelancer_state", 1),
      (eq, "$g_457_service_return", 0),
      (neq, "$g_457_siege_auto_mode", 2),
      (gt, "$g_457_freelance_kind", 0),
      (gt, "$enlisted_party", 0), (party_is_active, "$enlisted_party"),
      (assign, ":end_contract", 0),
      (try_begin),
        (neq, "$players_kingdom", 0),
        (assign, ":end_contract", 1),
      (else_try),
        # Capture conditional-script success explicitly before testing for failure.
        (assign, ":road_employer_valid", 0),
        (try_begin),
          (call_script, "script_cf_457_freelance_live_party"),
          (assign, ":road_employer_valid", 1),
        (try_end),
        (eq, ":road_employer_valid", 0),
        (assign, ":end_contract", 1),
      (try_end),
      (eq, ":end_contract", 1),
    ], [(call_script, "script_457_freelance_end_road")]),

    # Record only a live opponent of the actual employer. Clear once the fight is over.
    (0.0, 0, 0, [
      (eq, "$freelancer_state", 1),
      (eq, "$g_457_service_return", 0),
      (neq, "$g_457_siege_auto_mode", 2),
      (gt, "$enlisted_party", 0), (party_is_active, "$enlisted_party"),
    ], [
      (assign, "$g_457_freelance_last_enemy", -1),
      (call_script, "script_457_service_battle_context"),
      (assign, ":opponent", reg1),
      (try_begin),
        (gt, ":opponent", 0), (party_is_active, ":opponent"),
        (assign, "$g_457_freelance_last_enemy", ":opponent"),
      (else_try),
        (assign, "$g_457_freelance_penalized_enemy", -1),
      (try_end),
    ]),

    # Expired leave/capture quest previously left service state 2 with no route back.
    (1.0, 0, 0, [
      (eq, "$freelancer_state", 2),
      (neg|check_quest_active, "qst_freelancer_vacation"),
      (neg|check_quest_active, "qst_freelancer_captured"),
    ], [(call_script, "script_457_freelance_end_lost_lord")]),

 #  CHECKS IF "$enlisted_party" HAS JOINED BATTLE
    (0.0, 0, 0, [
        (eq, "$freelancer_state", 1),
      (eq, "$g_457_service_return", 0),
	(check_quest_active, "qst_freelancer_enlisted"),
	(gt, "$enlisted_party", 0),
	(party_is_active, "$enlisted_party"),
    
    #collected nearby enemies->detach (post-battle)
    (try_begin), 
      (party_slot_ge, "p_freelancer_party_backup", slot_party_last_in_combat, 1),
      (map_free),
      (party_set_slot, "p_freelancer_party_backup", slot_party_last_in_combat, 0),
      (party_get_num_attached_parties, ":num_attached", "p_main_party"),
      (try_for_range_backwards, ":i", 0, ":num_attached"),
        (party_get_attached_party_with_rank, ":party", "p_main_party", ":i"),
        (party_detach, ":party"),
      (try_end),
    (try_end),
    
    #Is currently in battle; a personally withdrawn soldier must not
    #be pulled straight back into the same siege by the auto prompt.
        (eq, "$g_457_siege_auto_mode", 0),
        (call_script, "script_cf_457_service_in_battle"),
        (neg|troop_is_wounded, "trp_player"),
    ],
    [
        (jump_to_menu, "mnu_world_map_soldier"),
    ]),

#  CHECKS IF PLAYER WON THE REVOLT
    (1.0, 0, 0, [
        (check_quest_active, "qst_freelancer_revolt"),
    ],
    [ 
    (quest_get_slot, ":revolt_joiners", "qst_freelancer_revolt", slot_quest_target_party),
    (try_begin),
      (quest_slot_eq, "qst_freelancer_revolt", slot_quest_current_state, 0),
      (try_begin),
        (neg|party_is_active, "$enlisted_party"), #victory
        (try_begin),
          (gt, ":revolt_joiners", 0),
          (party_is_active, ":revolt_joiners"),
          (party_detach, ":revolt_joiners"),
          (quest_set_slot, "qst_freelancer_revolt", slot_quest_current_state, 1),
        (else_try),
          (call_script, "script_finish_quest", "qst_freelancer_revolt", 100),
        (try_end),
      (else_try),  #Defeat, enlisted party still active
        (try_begin),
          (gt, ":revolt_joiners", 0),
          (party_is_active, ":revolt_joiners"),
          (party_detach, ":revolt_joiners"),
          (remove_party, ":revolt_joiners"),
        (try_end),
        (call_script, "script_fail_quest", "qst_freelancer_revolt"),
        (call_script, "script_end_quest", "qst_freelancer_revolt"),
      (try_end),
      (assign, "$enlisted_party", 0),
    (try_end),
    
    (quest_slot_ge, "qst_freelancer_revolt", slot_quest_current_state, 1),

    (try_begin),
        (quest_slot_eq, "qst_freelancer_revolt", slot_quest_current_state, 1),

      (store_skill_level, ":cur_leadership", "skl_leadership", "trp_player"),
      (val_clamp, ":cur_leadership", 0, skill_effective_cap_457 + 1),
      (store_skill_level, ":cur_persuasion", "skl_persuasion", "trp_player"),
      (val_clamp, ":cur_persuasion", 0, skill_effective_cap_457 + 1),
      (store_add, ":chance", ":cur_persuasion", ":cur_leadership"),
      (val_add, ":chance", 10),
      (store_random_in_range, ":prisoner_state", 0, ":chance"),

      (try_begin),
        (is_between, ":prisoner_state", 0, 5),
        (call_script, "script_party_calculate_strength", "p_main_party", 0),
        (assign, ":main_strength", reg0),
        (call_script, "script_party_calculate_strength", ":revolt_joiners", 0),
        (assign, ":temp_strength", reg0),
        (ge, ":temp_strength", ":main_strength"),

        (party_get_num_prisoner_stacks, ":num_stacks", ":revolt_joiners"),
        (try_for_range, ":cur_stack", 0, ":num_stacks"),
          (party_prisoner_stack_get_troop_id, ":cur_troops", ":revolt_joiners", ":cur_stack"),
          (party_prisoner_stack_get_size, ":cur_size", ":revolt_joiners", ":cur_stack"),
          (party_remove_prisoners, ":revolt_joiners", ":cur_troops", ":cur_size"),
        (try_end),

        (quest_set_slot, "qst_freelancer_revolt", slot_quest_current_state, 2),
        
        (jump_to_menu, "mnu_457_revolt_betrayal"),
      (else_try),
        (is_between, ":prisoner_state", 5, 10),
        (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 25, 0),
        (remove_party, ":revolt_joiners"),
        (call_script, "script_finish_quest", "qst_freelancer_revolt", 100),
        (quest_set_slot, "qst_freelancer_revolt", slot_quest_current_state, 0),
      (else_try),
        (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 26, 0),
        (call_script, "script_party_add_party", "p_main_party", ":revolt_joiners"),
        (remove_party, ":revolt_joiners"),
        (call_script, "script_finish_quest", "qst_freelancer_revolt", 100),
        (quest_set_slot, "qst_freelancer_revolt", slot_quest_current_state, 0),
      (try_end),
    (else_try), #After fight with released prisoners
      (quest_slot_eq, "qst_freelancer_revolt", slot_quest_current_state, 2),
      (try_begin),
        (neg|party_is_active, ":revolt_joiners"),
        (neq, "$g_player_is_captive", 1),
        (call_script, "script_finish_quest", "qst_freelancer_revolt", 100),
      (else_try),
        (call_script, "script_fail_quest", "qst_freelancer_revolt"),
        (call_script, "script_end_quest", "qst_freelancer_revolt"),
      (try_end),
      (quest_set_slot, "qst_freelancer_revolt", slot_quest_current_state, 0),
    (try_end),
    ]),

# IF LEFT MOUSE CLICK GO TO SOLDIER'S MENU
    (0.0, 0, 0, [
        (eq, "$freelancer_state", 1),
        (eq, "$g_457_siege_auto_mode", 0),
        (eq, "$g_457_service_return", 0),
        (eq, "$g_457_service_raid_active", 0),
        (key_clicked, key_left_mouse_button),

        (set_fixed_point_multiplier, 1000),
        (mouse_get_position, pos0),
        (position_get_y, ":y", pos0),
        (gt, ":y", 50), #allows the camp, reports, quests, etc. buttons to be clicked
    ],
    [
        (jump_to_menu, "mnu_world_map_soldier"),
        (rest_for_hours_interactive, 9999, 4, 0),
    ]),

(24.0, 0, 0, [
        (eq, "$freelancer_state", 2),
    ],
    [
    (try_for_range, ":cur_quest", freelancer_quests_begin, freelancer_quests_end),
      (check_quest_active, ":cur_quest"),
      (quest_get_slot, ":days_left", ":cur_quest", slot_quest_expiration_days),
      (ge, ":days_left", 1),
      (val_sub, ":days_left", 1), #to give extra warning...before this whole trigger is merged over to simple triggers or into the quest pack
      (try_begin),
        (eq, ":days_left", 5),
        (str_store_troop_name, s13, "$enlisted_lord"),
        (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 27, "$enlisted_lord"),
      (else_try),
        (is_between, ":days_left", 2, 5),
        (assign, reg0, ":days_left"),
        (display_message, "@You have {reg0} days left until you are declared as a deserter!"),
      (else_try),
        (eq, ":days_left", 1),
        (str_store_troop_name, s13, "$enlisted_lord"),
        (call_script, "script_add_notification_menu", "mnu_457_campaign_event", 28, "$enlisted_lord"),
      (try_end),
    (try_end),
    ]),


#+freelancer end

    (0,0,ti_once,[],[
    	(party_add_particle_system, "p_volcano1", "psys_torch_fire_sparks"),
	(party_add_particle_system, "p_volcano1", "psys_map_village_looted_smoke"),

    	(party_add_particle_system, "p_volcano2", "psys_torch_fire_sparks"),
	(party_add_particle_system, "p_volcano2", "psys_map_village_looted_smoke"),
    ]),

    # Fallback if the map was busy during ti_on_switch_to_map.
    (0, 0, 0, [(gt, "$g_457_join_party", 0), (map_free)], [
        (call_script, "script_457_complete_service_offer"),
    ]),
]

# This generates the code for expedition related files

# Python 3.6 or later
from pathlib import Path
import os
import sys
import codecs
import pprint
import re

expedition_duration = 242  # normal 242 (arbitrary but want within same year yet not too close to end), change to 3 for testing

menu_event_number = 3  # Called from disasters/pulse_system If this number changes must also change there
expedition_arrival_start_number = 100
expedition_landing_start_number = 200
expedition_success_start_number = 300
expedition_total_failure_start_number = 400
expedition_map_failure_start_number = 500
expedition_trade_failure_start_number = 600
expedition_no_attack_failure_start_number = 700
expedition_decision_events_start_number = 800


class Expedition:
    def __init__(self, name, localized_name, ai_preference, target_type, associated_TN):
        self.name = name
        self.localized_name = localized_name
        self.ai_preference = ai_preference
        self.target_type = target_type
        self.associated_TN = associated_TN
        self.node_tech_reqs = []
        self.target_provinces = []

    def set_node_tech_reqs(self, node_tech_reqs):  # should be list of tuple pairs of node name and tech level
        assert len(self.node_tech_reqs) == 0, "Should only done once, setting to an empty list."
        self.node_tech_reqs = node_tech_reqs

trade_nodes = {'Gulf of Tehuantepec': 1, 'Western Valley': 2, 'Gulf of Mexico': 3, 'Mexico': 4, 'Northern Andes': 5, 'Chile': 6, 'Lima': 7, 'Colombia': 8, 
                'Lahore': 9, 'Central Asia': 10, 'Khorasan': 11, 'Sindh': 12, 'Persia': 13, 'Arabia': 14, 'Mexican Gulf': 15, 'Panama': 16, 
                'Caribbean': 17, 'Caspian': 18, 'Middle East': 19, 'Algeria': 20, 'Dnieper': 21, 'Caucasus': 22, 'Northern Caucasus': 23, 'Lviv': 24, 
                'Crimea': 25, 'Anatolia': 26, 'Pontus': 27, 'North Sea': 28, 'Northern Britannia': 29, 'Channel': 30, 'Levant': 31, 'Cairo': 32, 
                'Gallic Coast': 33, 'France': 34, 'West France': 35, 'South France': 36, 'Coastal Morocco': 37, 'Iberia': 38, 'Strait of Gibraltar': 39, 'Grenada': 40, 
                'Tunis': 41, 'Aegean': 42, 'Lower Danube': 43, 'Illyrian Coast': 44, 'East Spain': 45, 'West Med': 46, 'Venezia': 47, 'South Italy': 48 }

# Balancing notes: 13 for your own area, 15 for directly next to, 16 for if have coast to go along, 17 if need north/south accuracy
expeditions_list = []  # Expeditions must have appropriately named province groups in in map/provincegroup.txt
# the British Isles
expeditions_list.append(Expedition('british_isles', 'the British Isles', 0, 'Jumping Node', ['Channel', 'Northern Britannia']))
expeditions_list[-1].set_node_tech_reqs(
    [('South Italy', 23), ('Venezia', 23), ('West Med', 23), ('East Spain', 23), ('Illyrian Coast', 24), ('Lower Danube', 24), ('Aegean', 24), 
    ('Tunis', 23), ('Grenada', 23), ('Strait of Gibraltar', 23), ('Iberia', 23), ('Coastal Morocco', 23), ('South France', 23), ('West France', 23), 
    ('France', 23), ('Gallic Coast', 23), ('Cairo', 24), ('Levant', 24), ('Channel', 23), ('Northern Britannia', 23), ('North Sea', 23), ('Pontus', 25), 
    ('Anatolia', 25), ('Crimea', 25), ('Lviv', 25), ('Northern Caucasus', 26), ('Caucasus', 26), ('Dnieper', 26), ('Algeria', 23), ('Middle East', 26), 
    ('Caspian', 26), ('Caribbean', 26), ('Panama', 26), ('Mexican Gulf', 26), ('Arabia', 26), ('Persia', 27), ('Sindh', 28), ('Khorasan', 28), ('Central Asia', 28), ('Lahore', 28), ('Colombia', 26), 
    ('Lima', 28), ('Chile', 28), ('Northern Andes', 28), ('Mexico', 28), ('Western Valley', 28), ('Gulf of Mexico', 28), ('Gulf of Tehuantepec', 28)])
# France
expeditions_list.append(Expedition('france', 'France', 0, 'Jumping Node', ['West France', 'Gallic Coast']))
expeditions_list[-1].set_node_tech_reqs(
    [('South Italy', 23), ('Venezia', 23), ('West Med', 23), ('East Spain', 23), ('Illyrian Coast', 24), ('Lower Danube', 24), ('Aegean', 24), 
    ('Tunis', 23), ('Grenada', 23), ('Strait of Gibraltar', 23), ('Iberia', 23), ('Coastal Morocco', 23), ('South France', 23), ('West France', 23), 
    ('France', 23), ('Gallic Coast', 23), ('Cairo', 24), ('Levant', 24), ('Channel', 23), ('Northern Britannia', 23), ('North Sea', 23), ('Pontus', 25), 
    ('Anatolia', 25), ('Crimea', 25), ('Lviv', 25), ('Northern Caucasus', 26), ('Caucasus', 26), ('Dnieper', 26), ('Algeria', 23), ('Middle East', 26), 
    ('Caspian', 26), ('Caribbean', 26), ('Panama', 26), ('Mexican Gulf', 26), ('Arabia', 26), ('Persia', 27), ('Sindh', 28), ('Khorasan', 28), ('Central Asia', 28), ('Lahore', 28), ('Colombia', 26), 
    ('Lima', 28), ('Chile', 28), ('Northern Andes', 28), ('Mexico', 28), ('Western Valley', 28),  ('Gulf of Mexico', 28),('Gulf of Tehuantepec', 28)])
# Iberia
expeditions_list.append(Expedition('iberia', 'Iberia', 0, 'Jumping Node', ['Gallic Coast', 'Strait of Gibraltar']))
expeditions_list[-1].set_node_tech_reqs(
    [('South Italy', 23), ('Venezia', 23), ('West Med', 23), ('East Spain', 23), ('Illyrian Coast', 24), ('Lower Danube', 24), ('Aegean', 24), 
    ('Tunis', 23), ('Grenada', 23), ('Strait of Gibraltar', 23), ('Iberia', 23), ('Coastal Morocco', 23), ('South France', 23), ('West France', 23), 
    ('France', 23), ('Gallic Coast', 23), ('Cairo', 24), ('Levant', 24), ('Channel', 23), ('Northern Britannia', 23), ('North Sea', 23), ('Pontus', 25), 
    ('Anatolia', 25), ('Crimea', 25), ('Lviv', 25), ('Northern Caucasus', 26), ('Caucasus', 26), ('Dnieper', 26), ('Algeria', 23), ('Middle East', 26), 
    ('Caspian', 26), ('Caribbean', 26), ('Panama', 26), ('Mexican Gulf', 26), ('Arabia', 26), ('Persia', 27), ('Sindh', 28), ('Khorasan', 28), ('Central Asia', 28), ('Lahore', 28), ('Colombia', 26), 
    ('Lima', 28), ('Chile', 28), ('Northern Andes', 28), ('Mexico', 28), ('Western Valley', 28),  ('Gulf of Mexico', 28),('Gulf of Tehuantepec', 28)])
# the Iberian Islands
expeditions_list.append(Expedition('iberian_islands', 'the Iberian Islands', 200, 'Jumping Node', ['Strait of Gibraltar']))
expeditions_list[-1].set_node_tech_reqs(
    [('South Italy', 23), ('Venezia', 23), ('West Med', 23), ('East Spain', 23), ('Illyrian Coast', 24), ('Lower Danube', 24), ('Aegean', 24), 
    ('Tunis', 23), ('Grenada', 23), ('Strait of Gibraltar', 23), ('Iberia', 23), ('Coastal Morocco', 23), ('South France', 23), ('West France', 23), 
    ('France', 23), ('Gallic Coast', 23), ('Cairo', 24), ('Levant', 24), ('Channel', 23), ('Northern Britannia', 23), ('North Sea', 23), ('Pontus', 25), 
    ('Anatolia', 25), ('Crimea', 25), ('Lviv', 25), ('Northern Caucasus', 26), ('Caucasus', 26), ('Dnieper', 26), ('Algeria', 23), ('Middle East', 26), 
    ('Caspian', 26), ('Caribbean', 26), ('Panama', 26), ('Mexican Gulf', 26), ('Arabia', 26), ('Persia', 27), ('Sindh', 28), ('Khorasan', 28), ('Central Asia', 28), ('Lahore', 28), ('Colombia', 26), 
    ('Lima', 28), ('Chile', 28), ('Northern Andes', 28), ('Mexico', 28), ('Western Valley', 28),  ('Gulf of Mexico', 28),('Gulf of Tehuantepec', 28)])
# Northwest Africa
expeditions_list.append(Expedition('northwest_africa', 'Northwest Africa', 100, 'Jumping Node', ['Strait of Gibraltar']))
expeditions_list[-1].set_node_tech_reqs(
    [('South Italy', 23), ('Venezia', 23), ('West Med', 23), ('East Spain', 23), ('Illyrian Coast', 24), ('Lower Danube', 24), ('Aegean', 24), 
    ('Tunis', 23), ('Grenada', 23), ('Strait of Gibraltar', 23), ('Iberia', 23), ('Coastal Morocco', 23), ('South France', 23), ('West France', 23), 
    ('France', 23), ('Gallic Coast', 23), ('Cairo', 24), ('Levant', 24), ('Channel', 23), ('Northern Britannia', 23), ('North Sea', 23), ('Pontus', 25), 
    ('Anatolia', 25), ('Crimea', 25), ('Lviv', 25), ('Northern Caucasus', 26), ('Caucasus', 26), ('Dnieper', 26), ('Algeria', 23), ('Middle East', 26), 
    ('Caspian', 26), ('Caribbean', 26), ('Panama', 26), ('Mexican Gulf', 26), ('Arabia', 26), ('Persia', 27), ('Sindh', 28), ('Khorasan', 28), ('Central Asia', 28), ('Lahore', 28), ('Colombia', 26), 
    ('Lima', 28), ('Chile', 28), ('Northern Andes', 28), ('Mexico', 28), ('Western Valley', 28),  ('Gulf of Mexico', 28),('Gulf of Tehuantepec', 28)])
# Cuba
expeditions_list.append(Expedition('cuba', 'Cuba', 800, 'Colonial Node', ['Caribbean']))
expeditions_list[-1].set_node_tech_reqs(
    [('Gulf of Tehuantepec', 23), ('Western Valley', 23), ('Gulf of Mexico', 23), ('Mexico', 23), ('Northern Andes', 23), ('Chile', 23), ('Lima', 23), ('Colombia', 23),
    ('Mexican Gulf', 24), ('Panama', 24), ('Caribbean', 20),
    ('North Sea', 29), ('Northern Britannia', 19), ('Channel', 29),
    ('Gallic Coast', 29), ('France', 29), ('West France', 29), ('South France', 29), ('Coastal Morocco', 29), ('Iberia', 29), ('Strait of Gibraltar', 29), ('Grenada', 29),
    ('Tunis', 28), ('Aegean', 29), ('Lower Danube', 29), ('Illyrian Coast', 30), ('East Spain', 29), ('West Med', 29), ('Venezia', 30), ('South Italy', 29),
    ('Caspian', 32), ('Middle East', 32), ('Algeria', 32), ('Dnieper', 32), ('Caucasus', 32), ('Northern Caucasus', 32), ('Lviv', 32),
    ('Crimea', 32), ('Anatolia', 32), ('Pontus', 32), ('Levant', 32), ('Cairo', 32),
    ('Lahore', 35), ('Central Asia', 35), ('Khorasan', 35), ('Sindh', 35), ('Persia', 35), ('Arabia', 35)])
# Hispaniola
expeditions_list.append(Expedition('hispaniola', 'Hispaniola', 800, 'Colonial Node', ['Caribbean']))
expeditions_list[-1].set_node_tech_reqs(
    [('Gulf of Tehuantepec', 23), ('Western Valley', 23), ('Gulf of Mexico', 23), ('Mexico', 23), ('Northern Andes', 23), ('Chile', 23), ('Lima', 23), ('Colombia', 23),
    ('Mexican Gulf', 24), ('Panama', 24), ('Caribbean', 20),
    ('North Sea', 29), ('Northern Britannia', 19), ('Channel', 29),
    ('Gallic Coast', 29), ('France', 29), ('West France', 29), ('South France', 29), ('Coastal Morocco', 29), ('Iberia', 29), ('Strait of Gibraltar', 29), ('Grenada', 29),
    ('Tunis', 28), ('Aegean', 29), ('Lower Danube', 29), ('Illyrian Coast', 30), ('East Spain', 29), ('West Med', 29), ('Venezia', 30), ('South Italy', 29),
    ('Caspian', 32), ('Middle East', 32), ('Algeria', 32), ('Dnieper', 32), ('Caucasus', 32), ('Northern Caucasus', 32), ('Lviv', 32),
    ('Crimea', 32), ('Anatolia', 32), ('Pontus', 32), ('Levant', 32), ('Cairo', 32),
    ('Lahore', 35), ('Central Asia', 35), ('Khorasan', 35), ('Sindh', 35), ('Persia', 35), ('Arabia', 35)])
# Caribbean
expeditions_list.append(Expedition('caribbean', 'Caribbean', 800, 'Jumping Node', ['Caribbean']))
expeditions_list[-1].set_node_tech_reqs(
    [('Gulf of Tehuantepec', 23), ('Western Valley', 23), ('Gulf of Mexico', 23), ('Mexico', 23), ('Northern Andes', 23), ('Chile', 23), ('Lima', 23), ('Colombia', 23),
    ('Mexican Gulf', 24), ('Panama', 24), ('Caribbean', 20),
    ('North Sea', 29), ('Northern Britannia', 19), ('Channel', 29),
    ('Gallic Coast', 29), ('France', 29), ('West France', 29), ('South France', 29), ('Coastal Morocco', 29), ('Iberia', 29), ('Strait of Gibraltar', 29), ('Grenada', 29),
    ('Tunis', 28), ('Aegean', 29), ('Lower Danube', 29), ('Illyrian Coast', 30), ('East Spain', 29), ('West Med', 29), ('Venezia', 30), ('South Italy', 29),
    ('Caspian', 32), ('Middle East', 32), ('Algeria', 32), ('Dnieper', 32), ('Caucasus', 32), ('Northern Caucasus', 32), ('Lviv', 32),
    ('Crimea', 32), ('Anatolia', 32), ('Pontus', 32), ('Levant', 32), ('Cairo', 32),
    ('Lahore', 35), ('Central Asia', 35), ('Khorasan', 35), ('Sindh', 35), ('Persia', 35), ('Arabia', 35)])
# Atlantic Colombia
expeditions_list.append(Expedition('atlantic_colombia', 'Atlantic Colombia', 300, 'Colonial Node', ['Northern Andes']))
expeditions_list[-1].set_node_tech_reqs(
    [('Gulf of Tehuantepec', 23), ('Western Valley', 23), ('Gulf of Mexico', 23), ('Mexico', 23), ('Northern Andes', 23), ('Chile', 23), ('Lima', 23), ('Colombia', 23),
    ('Mexican Gulf', 24), ('Panama', 24), ('Caribbean', 20),
    ('North Sea', 30), ('Northern Britannia', 23), ('Channel', 30),
    ('Gallic Coast', 30), ('France', 30), ('West France', 30), ('South France', 30), ('Coastal Morocco', 30), ('Iberia', 30), ('Strait of Gibraltar', 32), ('Grenada', 30),
    ('Tunis', 29), ('Aegean', 30), ('Lower Danube', 30), ('Illyrian Coast', 30), ('East Spain', 30), ('West Med', 30), ('Venezia', 30), ('South Italy', 29),
    ('Caspian', 32), ('Middle East', 32), ('Algeria', 32), ('Dnieper', 32), ('Caucasus', 32), ('Northern Caucasus', 32), ('Lviv', 32),
    ('Crimea', 32), ('Anatolia', 32), ('Pontus', 32), ('Levant', 32), ('Cairo', 32),
    ('Lahore', 35), ('Central Asia', 35), ('Khorasan', 35), ('Sindh', 35), ('Persia', 35), ('Arabia', 35)])
# Atlantic Mexico
expeditions_list.append(Expedition('atlantic_mexico', 'Atlantic Mexico', 1600, 'Colonial Node', ['Gulf of Mexico', 'Panama']))
expeditions_list[-1].set_node_tech_reqs(
    [('Gulf of Tehuantepec', 20), ('Western Valley', 20), ('Gulf of Mexico', 20), ('Mexico', 20), ('Northern Andes', 23), ('Chile', 23), ('Lima', 23), ('Colombia', 23),
    ('Mexican Gulf', 20), ('Panama', 20), ('Caribbean', 20),
    ('North Sea', 30), ('Northern Britannia', 23), ('Channel', 30),
    ('Gallic Coast', 30), ('France', 30), ('West France', 30), ('South France', 30), ('Coastal Morocco', 30), ('Iberia', 30), ('Strait of Gibraltar', 32), ('Grenada', 30),
    ('Tunis', 30), ('Aegean', 31), ('Lower Danube', 31), ('Illyrian Coast', 31), ('East Spain', 31), ('West Med', 31), ('Venezia', 31), ('South Italy', 30),
    ('Caspian', 31), ('Middle East', 31), ('Algeria', 31), ('Dnieper', 31), ('Caucasus', 31), ('Northern Caucasus', 31), ('Lviv', 31),
    ('Crimea', 31), ('Anatolia', 31), ('Pontus', 31), ('Levant', 31), ('Cairo', 31),
    ('Lahore', 35), ('Central Asia', 35), ('Khorasan', 35), ('Sindh', 35), ('Persia', 35), ('Arabia', 35)])

# Jiangxi, Volga, Jazira, Lower Danube

can_trigger_MAM_event_15 = ['east_africa', 'indian_ocean', 'arabia', 'indian_ocean', 'western_india', 'southern_india']

# Setup expeditions unlocks dict with keys for each tradenode holding an empty list
expedition_unlocks = {}
for node in trade_nodes:
    expedition_unlocks[node] = []

# Fill expeditions unlocked dict for when you unlock expeditions based on your capital location
for expedition in expeditions_list:
    assert len(set([i[0] for i in expedition.node_tech_reqs])) == len(expedition.node_tech_reqs)  # Assert all trade nodes are unique
    assert len(trade_nodes) == len(expedition.node_tech_reqs), f"{expedition.name} is missing some tech reqs"  # Assert all trade nodes were included
    for (trade_node, tech) in expedition.node_tech_reqs:
        assert trade_node in trade_nodes, f"{trade_node} spelled incorrectly"  # Assert all trade nodes are spelled correctly
        assert tech >= 13
        assert tech < 50
        expedition_unlocks[trade_node].append((expedition.localized_name, int(tech)))
for key in expedition_unlocks:  # Sort the list in each each tradenode by teach level
    expedition_unlocks[key].sort(key=lambda x: x[1])
assert len(trade_nodes) == len(expedition_unlocks), "Expedition unlocks should have 1 key per trade node"

num_total_expeditions = len(expeditions_list)

hash_line = "############################################################################################################\n"

decisions_frame_top = """\
country_decisions = {

	# Decision to highlight all expedition provinces and toggle other expedition decisions
	MEC_Expeditions_Decision = {
        major = yes
		potential = { # Always visible for players
			ai = no
		}
		provinces_to_highlight = { # Highlight provinces for all expeditions
			OR = {
"""

decisions_frame_bottom = """\
			}
		}
		allow = { # Always allow
			custom_trigger_tooltip = {
				tooltip = MEC_Expeditions_Decision_Highlight_All
				always = yes
			}
		}
		effect = { # Toggle showing decisions for all expeditions
			custom_tooltip = MEC_Expeditions_Decision_Effect
			if = {
				limit = {
					has_country_flag = MEC_Expeditions_Show_Decisions
				}
				clr_country_flag = MEC_Expeditions_Show_Decisions
			}
			else = {
				set_country_flag = MEC_Expeditions_Show_Decisions
			}
		}
		ai_will_do = { # AI doesn't need informational decisions
			factor = 0
		}
	}
"""

decision_toggle_expeditions = """\
	MEC_Expeditions_Decision_toggle_expeditions = {
        major = yes
		potential = {
			has_country_flag = MEC_Expeditions_Show_Decisions
			OR = {
				has_idea = exploration_ideas_3
				has_country_modifier = can_colonize_country_modifier
			}
		}
		allow = {
			OR = {
				has_idea = exploration_ideas_3
				has_country_modifier = can_colonize_country_modifier
			}
		}
		effect = {
			if = {
				limit = {
					has_country_flag = MEC_Expeditions_paused
				}
				custom_tooltip = MEC_Expeditions_Decision_toggle_expeditions_restart
				clr_country_flag = MEC_Expeditions_paused
			}
			else = {
				custom_tooltip = MEC_Expeditions_Decision_toggle_expeditions_stop
				set_country_flag = MEC_Expeditions_paused
			}
		}
		ai_will_do = {
			factor = 0
		}
	}
"""

decision_toggle_always_fight = """\
	MEC_Expeditions_Decision_toggle_always_fight = {
        major = yes
		potential = {
			has_country_flag = MEC_Expeditions_Show_Decisions
		}
		allow = {
		    ai = no
		}
		effect = {
			if = {
				limit = {
					has_country_flag = MEC_Expeditions_always_fight
				}
				custom_tooltip = MEC_Expeditions_Decision_toggle_always_fight_no
				clr_country_flag = MEC_Expeditions_always_fight
			}
			else = {
				custom_tooltip = MEC_Expeditions_Decision_toggle_always_fight_yes
				set_country_flag = MEC_Expeditions_always_fight
			}
		}
		ai_will_do = {
			factor = 0
		}
	}
"""

# Has variables: event_num
select_expedition_frame_top = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.name
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes
	
"""

# Has variables: event_num, expedition_name
select_expedition_option_repeat_frame_top = """\
	option = {{
		name = MEC_Expeditions.{event_num}.{expedition_name}_repeat
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:selected expedition to:{expedition_name}:repeated"
		trigger = {{
			MEC_Expeditions_available_{expedition_name}_trigger = yes
			has_country_flag = MEC_Expeditions_sent_{expedition_name}
		}}
		ai_chance = {{
			factor = {ai_base_chance}
"""
# Has variables: event_num, expedition_name
select_expedition_option_regular_frame_top = """\
	option = {{
		name = MEC_Expeditions.{event_num}.{expedition_name}
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:selected expedition to:{expedition_name}"
		trigger = {{
			MEC_Expeditions_available_{expedition_name}_trigger = yes
			NOT = {{ has_country_flag = MEC_Expeditions_sent_{expedition_name} }}
		}}
		ai_chance = {{
			factor = {ai_base_chance}
"""
# Has variables: expedition_name
select_expedition_option_frame_bottom_jumping_node = """\
			modifier = {{ # Less likely to send expeditions to places you already have a province
				factor = 0.1
				num_of_provinces_owned_or_owned_by_non_sovereign_subjects_with = {{
					province_group = expedition_provs.{expedition_name}
					OR = {{
						has_province_modifier = trading_post_province
						has_province_flag = TN_Natural
						}}
					value = 1
				}}
			}}
"""
# Has variables: expedition_name
select_expedition_option_frame_bottom_colonial_node = """\
			modifier = {{ # More likely to send expeditions to places you already have a province
				factor = 5
				num_of_provinces_owned_or_owned_by_non_sovereign_subjects_with = {{
					value = 1
					province_group = expedition_provs.{expedition_name}
				}}
			}}
"""
# Has variables: expedition_name
select_expedition_option_frame_bottom_chinese_mainland = """\
			modifier = {{ # Stop AI from sending expeditions to mainlaind China if all of the coast is held by the Emperor. Meant to stop dragging relations to -200. harming trade and causing wars
				factor = 0
				expedition_provs.{expedition_name} = {{
					type = all 
					is_empty = no
					OR = {{
						owner = {{ is_emperor_of_china_meiou = yes }}
						owner = {{ overlord = {{ is_emperor_of_china_meiou = yes }} }}
						owner = {{ overlord = {{ overlord = {{ is_emperor_of_china_meiou = yes }} }} }}
					}}
				}}
			}}
			modifier = {{ # Less likely to send expeditions to places you already have a province
				factor = 0.1
				num_of_provinces_owned_or_owned_by_non_sovereign_subjects_with = {{
					province_group = expedition_provs.{expedition_name}
					OR = {{
						has_province_modifier = trading_post_province
						has_province_flag = TN_Natural
						}}
					value = 1
				}}
			}}
"""
# Has variables: expedition_name, event_num_arrival, event_num_total_failure, event_num_map_failure, event_num_trade_failure, expedition_duration, ai_base_chance, clr_all_sent_flags
select_expedition_option_frame_TN_link_check_top = """\
			modifier = { # Less likely to send expeditions to places you have no trade node connection with
				factor = 0 
				NOT = {is_year = 1650}
"""
select_expedition_option_frame_TN_link_check_inside = """\
				NOT = {{
					num_of_provinces_owned_or_owned_by_non_sovereign_subjects_with = {{
						value = 1
                        OR = {{
                            province_group = tradenode_mult_{TN}
                            province_group = tradenode_{TN}
                        }}
					}}
				}}
"""

select_expedition_option_claim_frame = """\
			modifier = {{ # Stop AI from sending expeditions to colonial regions already populated by another colonisers
				factor = 0.02
				calc_true_if = {{
					all_province = {{
						province_group=expedition_provs.{expedition_name}
						NOT = {{country_or_non_sovereign_subject_holds = ROOT}}
						owner = {{
							OR = {{
								is_colonial_nation = yes
								is_former_colonial_nation = yes
								has_idea = exploration_ideas_1
							}}
						}}
					}}
					amount = 2
				}}
				NOT={{
					num_of_provinces_owned_or_owned_by_non_sovereign_subjects_with = {{
						value = 2
						province_group = expedition_provs.{expedition_name}
					}}
				}}
			}}
"""

# Has variables: expedition_name, event_num_arrival, event_num_total_failure, event_num_map_failure, event_num_trade_failure, expedition_duration, ai_base_chance, clr_all_sent_flags
select_expedition_option_frame_bottom = """\
			modifier = {{ # Far less likely to send expeditions to places you failed a takeover attempt at
				factor = 0.1
				has_country_modifier = MEC_Modifier_Expedition_Failed_{expedition_name}
			}}
			modifier = {{ # Stop AI from loosing expeditions of provinces owned by comparable nations
				factor = 0.05
				expedition_provs.{expedition_name} = {{
					type = all 
					is_empty = no
					owner = {{ check_key = {{ lhs = tech_mil which = ROOT }} }}
				}}
			}}
		}}
		hidden_effect = {{
			add_country_modifier = {{
				name = MEC_Modifier_Expedition_{expedition_name}
				duration = {expedition_duration}
			}}
{clr_all_sent_flags}
			set_country_flag = MEC_Expeditions_sent_{expedition_name}
		}}
		if = {{
			limit = {{
				has_idea = colonialism_ideas_1
			}}
			random_list = {{
				80 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_arrival}
						days = {expedition_duration} random = 25
					}}
				}}
				10 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_trade_failure}
						days = {expedition_duration} random = 25
					}}
				}}
				5 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_map_failure}
						days = {expedition_duration} random = 25
					}}
				}}
				5 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_total_failure}
						days = {expedition_duration} random = 25
					}}
				}}
			}}
		}}
		else = {{
			random_list = {{
				40 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_arrival}
						days = {expedition_duration} random = 25
					}}
				}}
				15 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_trade_failure}
						days = {expedition_duration} random = 25
					}}
				}}
				15 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_map_failure}
						days = {expedition_duration} random = 25
					}}
				}}
				30 = {{
					country_event = {{
						id = MEC_Expeditions.{event_num_total_failure}
						days = {expedition_duration} random = 25
					}}
				}}
			}}
		}}
		expedition_provs.{expedition_name} = {{
			clr_province_flag = MEC_Expeditions_owned_by_sender_or_subjects
		}}
	}}
"""

# Has variables: event_num, event_num_landing, expedition_name, event_num_total_failure
expedition_arrival_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes
	hidden = yes
	
	option = {{
		name = MEC_Expeditions.arrival
		if = {{ # Have to check again in case of change while expedition was in progress
			limit = {{ 
				expedition_provs.{expedition_name} = {{
					MEC_Expeditions_eligible_province_trigger = yes
				}}
			}}
			set_key = {{ # Counter for loop
				lhs = Tmp_7
				value = 20
			}}
			set_key = {{ # High initial value to guarantee first province will be lower
				lhs = Tmp_8
				value = 1000
			}}
			while = {{
				limit = {{ # Exit loop when counter is below 1
					check_key = {{
						lhs = Tmp_7
						value = 1
					}}
				}}
			    if = {{ # if best value is negative (aka empty with feature)
			        limit = {{
			            NOT = {{
                            check_key = {{
                                lhs = Tmp_8
                                value = 0
                            }}
                        }}
			        }}
			        # Multiply best value by 5 and then add (it's negative) to loop counter
			        set_key = {{
			            lhs = Tmp_6
			            which = Tmp_8
			        }}
			        multiply_key = {{ 
			            lhs = Tmp_6
			            value = 5
			        }}
			        change_key = {{ 
			            lhs = Tmp_7
			            which = Tmp_6
			        }}
			    }}
			    else = {{
                    subtract_key = {{ # Reduce loop counter
                        lhs = Tmp_7
                        value = 1
                    }}
				}}
				random_province = {{  # In province group, not owned by sender or their subjects, and doesn't have truce with owner
					limit = {{ 
						province_group = expedition_provs.{expedition_name}
						MEC_Expeditions_eligible_province_trigger = yes
					}}
					MEC_Expeditions_defence_calc_effect = yes # Sets Tmp 0-4, 9
                    set_key = {{ # Copy current best number from country into this scope
                        lhs = Tmp_8
                        which = ROOT
                    }}
                    if = {{ # If the current province number is better target (lower number) then set it as the new target
                        limit = {{ # 8 < 2
                            NOT = {{ 
                                check_key = {{ 
                                    lhs = Tmp_9
                                    which = Tmp_8
                                }}
                            }}
                        }}
                        save_event_target_as = MEC_Expedition_Target_Province
                        set_key = {{ # Overwrite the number in this scope
                            lhs = Tmp_8
                            which = Tmp_9
                        }}
                        ROOT = {{ # Copy the overwrite to the country scope
                            set_key = {{
                                lhs = Tmp_8
                                which = PREV
                            }}
                        }}
					}}
				}}
			}} 
			event_target:MEC_Expedition_Target_Province = {{ # Call the landing event on the province that was found to be best
			    if = {{ # If player has selected to always fight, skip landing event
			        limit = {{
			            is_empty = no
			            owner = {{
			                has_country_flag = MEC_Expeditions_always_fight
			            }}
			        }}
			        export_to_key = {{ # Expedition sender mil tech
                        lhs = MEC_Expeditions_Comparison
                        value = mil_tech
                        who = FROM
                    }}
                    if = {{
                        limit = {{
                            has_global_flag = romanus_pontifex_expedition_boost
                            FROM = {{
                                religion = catholic
                            }}
                            owner = {{
                                NOT = {{
                                    religion = catholic
                                }}
                            }}
                        }}
                        change_key = {{
                            lhs = MEC_Expeditions_Comparison
                            value = 1
                        }}
                    }}
                    MEC_Expeditions_defence_calc_effect = yes # Sets Tmp 0-4, 9
                    subtract_key = {{
                        lhs = MEC_Expeditions_Comparison
                        which = Tmp_9
                    }}
		            {landing_success}  
			    }}
			    else = {{
                    province_event = {{ # Call landing event
                        id = MEC_Expeditions.{event_num_landing}
                        days = 0
                    }}
				}}
			}}
		}} 
		else = {{
			country_event = {{ # Call failure event
				id = MEC_Expeditions.{event_num_total_failure}
				days = 0
			}}
		}}
		expedition_provs.{expedition_name} = {{
			clr_province_flag = MEC_Expeditions_owned_by_sender_or_subjects
		}}
	}}
}}
"""

# Tmp key values set by this effect 0: Harbour level or current owner mil tech, 1: Feature level or doubled fort level, 2: colony, 3: manpower, 4: prov size, 9: total
province_defence_calculation = """\
MEC_Expeditions_defence_calc_effect = {
    if = { # If uncolonized province
        limit = {
            is_empty = yes
        }
        set_key = {
            lhs = Tmp_0
            value = 0
        }
        set_key = {
            lhs = Tmp_1
            value = 0
        }
        # Set Tmp_0 based on level of harbour
        if = {
            limit = {
                has_province_flag = TN_Harbour_Major
            }
            change_key = {
                lhs = Tmp_0
                value = -5
            }
        }
        if = {
            limit = {
                has_province_flag = TN_Harbour_Important
            }
            change_key = {
                lhs = Tmp_0
                value = -3
            }
        }
        if = {
            limit = {
                has_province_flag = TN_Harbour_Minor
            }
            change_key = {
                lhs = Tmp_0
                value = -1
            }
        }
        # Set Tmp_1 based on level of natural feature
        if = {
            limit = {
                has_province_flag = TN_Natural_Major
            }
            change_key = {
                lhs = Tmp_1
                value = -3
            }
        }
        if = {
            limit = {
                has_province_flag = TN_Natural_Important
            }
            change_key = {
                lhs = Tmp_1
                value = -2
            }
        }
        if = {
            limit = {
                has_province_flag = TN_Natural_Minor
            }
            change_key = {
                lhs = Tmp_1
                value = -1
            }
        }
        # Modify Tmp_1 based on adjacency of friendly province
        if = {
            limit = {
                any_neighbor_province = {
                    country_or_subject_holds = ROOT
                }
            }
            change_key = {
                lhs = Tmp_1
                value = -1
            }
        }
        # Total values from harbours and natural features
        set_key = {
            lhs = Tmp_9
            which = Tmp_0
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_1
        }
    }
    else = {
        export_to_key = { # Current owner mil tech
            lhs = Tmp_0
            value = mil_tech
            who = owner
        }
        export_to_key = { # Get defender fort level
            lhs = Tmp_1
            value = trigger_value:fort_level
        }
        multiply_key = { # Double fort bonus
            lhs = Tmp_1
            value = 2
        }
        set_key = {
            lhs = Tmp_2
            value = 0
        }
        if = {
            limit = { # Bonus against incomplete colonies
                is_colony = yes
            }
            change_key = {
                lhs = Tmp_2
                value = -5
            }
        }
        # Sum manpower in province
        set_key = {
            lhs = Tmp_3
            value = 0
        }
        change_key = {
            lhs = Tmp_3
            which = Tax_MP
        }
        change_key = {
            lhs = Tmp_3
            which = Tax_NOMP
        }
        change_key = {
            lhs = Tmp_3
            which = Tax_BGMP
        }
        change_key = {
            lhs = Tmp_3
            which = Tax_TRMP
        }
        if = { # If manpower sum > 10 set 5 elif > 7 set 4 elif > 4 set 2 elif > 2 set 1
            limit = {
                check_key = {
                    lhs = Tmp_3
                    value = 10
                }
            }
            set_key = {
                lhs = Tmp_3
                value = 5
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Tmp_3
                    value = 7
                }
            }
            set_key = {
                lhs = Tmp_3
                value = 4
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Tmp_3
                    value = 4
                }
            }
            set_key = {
                lhs = Tmp_3
                value = 2
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Tmp_3
                    value = 2
                }
            }
            set_key = {
                lhs = Tmp_3
                value = 1
            }
        }
        else = {
            set_key = {
                lhs = Tmp_3
                value = 0
            }
        }
        set_key = {
            lhs = Tmp_4
            value = 0
        }
        if = { # If Land Province Size > 700 set 5 elif > 400 set 3 elif >250 set 2 elif > 100 set 1
            limit = {
                check_key = {
                    lhs = Land_Size
                    value = 700
                }
            }
            set_key = {
                lhs = Tmp_4
                value = 5
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Land_Size
                    value = 400
                }
            }
            set_key = {
                lhs = Tmp_4
                value = 3
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Land_Size
                    value = 250
                }
            }
            set_key = {
                lhs = Tmp_4
                value = 2
            }
        }
        else_if = {
            limit = {
                check_key = {
                    lhs = Land_Size
                    value = 100
                }
            }
            set_key = {
                lhs = Tmp_4
                value = 1
            }
        }
        # Sum all values into Tmp_9 for total defence value
        set_key = {
            lhs = Tmp_9
            value = 0
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_0
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_1
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_2
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_3
        }
        change_key = {
            lhs = Tmp_9
            which = Tmp_4
        }
	}
}
"""

# Uses MEC_Expeditions_Comparison to decide whether to call success or failure event
# Has variables: event_num_success, event_num_total_failure, expedition_name, event_num_no_attack_failure
landing_success = """\
if = {{ # Use MEC_Expeditions_Comparison as success chance
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 10
        }}
    }}
    FROM = {{ # 100%
        country_event = {{ # Success
            id = MEC_Expeditions.{event_num_success}
            days = 0
        }}
    }} 
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 9
        }}
    }}
    random_list = {{
        90 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        10 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 7300 # 20 years
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 8
        }}
    }}
    random_list = {{
        80 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        20 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 7
        }}
    }}
    random_list = {{
        70 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        30 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 6
        }}
    }}
    random_list = {{
        60 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        40 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 5
        }}
    }}
    random_list = {{
        50 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        50 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 4
        }}
    }}
    random_list = {{
        40 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        60 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else_if = {{
    limit = {{
        check_key = {{
            lhs = MEC_Expeditions_Comparison
            value = 3
        }}
    }}
    random_list = {{
        30 = {{
            FROM = {{
                country_event = {{ # Success
                    id = MEC_Expeditions.{event_num_success}
                    days = 0
                }}
            }} 
        }}
        70 = {{
            FROM = {{
                country_event = {{ # Failure
                    id = MEC_Expeditions.{event_num_total_failure}
                    days = 0
                }}
                hidden_effect = {{
                    add_country_modifier = {{
                        name = MEC_Modifier_Expedition_Failed_{expedition_name}
                        duration = 3650
                        hidden = yes
                    }}
                }}
            }}
        }}
    }}
}}
else = {{
    FROM = {{
        country_event = {{ # Failure
            id = MEC_Expeditions.{event_num_no_attack_failure}
            days = 0
        }}
        hidden_effect = {{
            add_country_modifier = {{
                name = MEC_Modifier_Expedition_Failed_{expedition_name}
                duration = 3650
                hidden = yes
            }}
        }}
    }}
}}
"""

# Has variables: event_num, event_num_success, expedition_name
expedition_landing_frame = """\
province_event = {{ # Called on province being colonized
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes
	
	immediate = {{
		hidden_effect = {{
			if = {{
				limit = {{
					is_empty = no
				}} # Note if make changes here also have to make changes to the similar section in the previous event
				export_to_key = {{ # Expedition sender mil tech
					lhs = MEC_Expeditions_Comparison
					value = mil_tech
					who = FROM
				}}
                if = {{
                    limit = {{
                        has_global_flag = romanus_pontifex_expedition_boost
                        FROM = {{
                            religion = catholic
                        }}
                        owner = {{
                            NOT = {{
                                religion = catholic
                            }}
                        }}
                    }}
                    change_key = {{
                        lhs = MEC_Expeditions_Comparison
                        value = 1
                    }}
                }}
				MEC_Expeditions_defence_calc_effect = yes # Sets Tmp 0-4, 9
				subtract_key = {{
					lhs = MEC_Expeditions_Comparison
					which = Tmp_9
				}}
				# Cap value between 0-10 for display purpose
                if = {{ # if >= 10 set to 10
                    limit = {{
                        check_key = {{
                            lhs = MEC_Expeditions_Comparison
                            value = 10
                        }}
                    }}
                    set_key = {{
                        lhs = MEC_Expeditions_Comparison
                        value = 10
                    }}
                }}
                else_if = {{ # if < 0 set to 0
                    limit = {{
                        NOT = {{
                            check_key = {{
                                lhs = MEC_Expeditions_Comparison
                                value = 0
                            }}
                        }}
                    }}
                    set_key = {{
                        lhs = MEC_Expeditions_Comparison
                        value = 0
                    }}
                }}
			}}
		}}
	}}

	option = {{
		name = MEC_Expeditions.colony
		trigger = {{
			is_empty = yes
		}}
		FROM = {{
			country_event = {{ 
				id = MEC_Expeditions.{event_num_success}
				days = 0
			}}
		}} 
	}}
	option = {{
		name = MEC_Expeditions.reject_trade_fort
		trigger = {{
			is_empty = no
		}}
		ai_chance = {{ # Higher ai chance when more likely to fight off colonizers
			factor = 1
			modifier = {{
				factor = 2
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 6
				}}
			}}
			modifier = {{
				factor = 4
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 5
				}}
			}}
			modifier = {{
				factor = 6
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 4
				}}
			}}
			modifier = {{
				factor = 10
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 3
				}}
			}}
			modifier = {{
				factor = 16
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 2
				}}
			}}
			modifier = {{
				factor = 20
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 1
				}}
			}}
			modifier = {{
				factor = 100
				NOT = {{
					check_key = {{
						lhs = MEC_Expeditions_Comparison
						value = 1
					}}
				}}
			}}
		}}
		{landing_success}
	}}
	option = {{
		name = MEC_Expeditions.always_reject_trade_fort
		trigger = {{
			is_empty = no
		}}
		ai_chance = {{
		    factor = 0
		}}
		owner = {{
		    set_country_flag = MEC_Expeditions_always_fight
		}}
        {landing_success}
	}}
	option = {{
		name = MEC_Expeditions.accept_trade_fort
		trigger = {{
			is_empty = no
		}}
		ai_chance = {{ # Higher ai chance when less likely to fight off colonizers
			factor = 1
			modifier = {{
				factor = 9
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 9
				}}
			}}
			modifier = {{
				factor = 4
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 8
				}}
			}}
			modifier = {{
				factor = 2
				check_key = {{
					lhs = MEC_Expeditions_Comparison
					value = 7
				}}
			}}
		}}
		owner = {{
			add_treasury = 100
			add_truce_with = FROM
		}}
		FROM = {{
			country_event = {{ 
				id = MEC_Expeditions.{event_num_success}
				days = 0
			}}
		}}
	}}
}}
"""

# Has variables: event_num, expedition_name
expedition_success_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes
	
	immediate = {{
		hidden_effect = {{
			expedition_provs.{expedition_name}_vision = {{ # Note this can cause crashes if the prov group has invalid province numbers
				discover_country = ROOT
			}}
			event_target:MEC_Expedition_Target_Province = {{ # FROM is the province, ROOT is the expedition sender
				if = {{ # if it is a colony then they get a claim on the province they're losing
					limit = {{ # Non-colonies will have cores so don't need anything added
						is_colony = yes
					}}
					add_claim = owner
				}}
				add_territorial_core = ROOT 
				
				if = {{ # Change religion and culture if empty province not in trade company or in trade company with no population
					limit = {{
						is_empty = yes
						has_province_flag = ColonyBecomesOwner
					}} 
					change_religion = ROOT # Re-evaluate and probably change after religion rework is complete
					change_culture = ROOT
					ROOT = {{
						capital_scope = {{
							event_target:MEC_Expedition_Target_Province = {{ set_key = {{ lhs = Plague_Resistance1 which = PREV }} }}
							event_target:MEC_Expedition_Target_Province = {{ set_key = {{ lhs = Plague_Resistance2 which = PREV }} }}
							event_target:MEC_Expedition_Target_Province = {{ set_key = {{ lhs = Plague_Resistance4 which = PREV }} }}
						    
						    event_target:MEC_Expedition_Target_Province = {{ divide_key = {{ lhs = Plague_Resistance1 value = 3 }} }}
						    event_target:MEC_Expedition_Target_Province = {{ divide_key = {{ lhs = Plague_Resistance2 value = 3 }} }}
						    event_target:MEC_Expedition_Target_Province = {{ divide_key = {{ lhs = Plague_Resistance4 value = 3 }} }}
						}}
						
                        if = {{
                            limit = {{
                                any_owned_province = {{
                                    check_key = {{ lhs = Plague_SpawnChance4 value = 0.1 }}
                                }}
                            }}                        
                            event_target:MEC_Expedition_Target_Province = {{
                                if = {{
                                    limit = {{
                                        has_province_flag = possible_malaria
                                    }}
                                    America_Malaria_Calculator = yes
                                }}
                                every_neighbor_province = {{
                                    limit = {{
                                        has_province_flag = possible_malaria
                                    }}
                                    America_Malaria_Calculator = yes
                                }}
                            }}
                        }}
                    }}
                }}
                # System for 'waking' up smallpox in America. 
                random_list = {{ 
                    1 = {{
                        event_target:MEC_Expedition_Target_Province = {{
                            if = {{
                                limit = {{
                                    continent = north_america                                                                 
                                }}
                                if = {{
                                    limit = {{
                                        has_global_flag = not_namerica_smallpox
                                        superregion = east_america_superregion
                                    }}
                                    every_neighbor_province = {{
                                        limit = {{
                                            NOT = {{
                                                check_key = {{ lhs = Plague_SpawnChance2 value = 0.1 }}
                                                check_key = {{ lhs = Plague_Resistance2 value = 0.1 }}
                                            }}
                                            owner = {{
                                                OR = {{
                                                    technology_group = andean
                                                    technology_group = mesoamerican
                                                    technology_group = south_american
                                                    technology_group = high_american
                                                }}
                                            }}
                                        }}
                                        #log = "MEC_Expeditions:[GetYear]:North America Smallpox Triggered from Expedition"
                                        province_event = {{ id = Plague_Spawner.221 days = 2555 random = 365 }}
                                    }}
                                }}
                                else_if = {{
                                    limit = {{
                                        has_global_flag = not_camerica_smallpox
                                        superregion = central_america_superregion
                                    }}
                                    every_neighbor_province = {{
                                        limit = {{
                                            NOT = {{
                                                check_key = {{ lhs = Plague_SpawnChance2 value = 0.1 }}
                                                check_key = {{ lhs = Plague_Resistance2 value = 0.1 }}
                                            }}
                                            owner = {{
                                                OR = {{
                                                    technology_group = andean
                                                    technology_group = mesoamerican
                                                    technology_group = south_american
                                                    technology_group = high_american
                                                }}
                                            }}
                                        }}
                                        #log = "MEC_Expeditions:[GetYear]:Central America Smallpox Triggered from Expedition"
                                        province_event = {{ id = Plague_Spawner.222 days = 2555 random = 365 }}
                                    }}
                                }}
                            }}
                            else_if = {{
                                limit = {{
                                    continent = south_america
                                    has_global_flag = not_samerica_smallpox
                                }}
                                every_neighbor_province = {{
                                    limit = {{
                                        NOT = {{
                                            check_key = {{ lhs = Plague_SpawnChance2 value = 0.1 }}
                                            check_key = {{ lhs = Plague_Resistance2 value = 0.1 }}
                                        }}
                                        owner = {{
                                            OR = {{
                                                technology_group = andean
                                                technology_group = mesoamerican
                                                technology_group = south_american
                                                technology_group = high_american
                                            }}
                                        }}
                                    }}
                                    #log = "MEC_Expeditions:[GetYear]:South America Smallpox Triggered from Expedition"
                                    province_event = {{ id = Plague_Spawner.2 days = 2555 random = 365 }}
                                }}
                            }}
                        }}
                    }}                      
                    2 = {{ 
                    }}
                }}                  
				if = {{ # If not empty add negative opinion for owner against expedition sender
					limit = {{
						is_empty = no
					}}
					#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:received negative opinion modifier from::[MEC_Expedition_Target_Province.Owner.GetName]"
					owner = {{
						add_opinion = {{
							who = ROOT
							modifier = MEC_Expeditions_taken_province
						}}
					}}
				}}
				cede_province = ROOT
				if = {{ # if it is a colony then instantly finish it
					limit = {{
						is_colony = yes
					}}
					add_colonysize = 1000
				}}
			}}
		}}
	}}
	
"""
# Has variables: expedition_name
expedition_success_confirmation_MAM_event_15 = """\
	option = {{
		name = MEC_Expeditions.expedition_success
        goto = MEC_Expedition_Target_Province
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:successful expedition to:{expedition_name}:[MEC_Expedition_Target_Province.GetName]"
		add_prestige = 3
		hidden_effect = {{ MAM = {{ country_event = {{ id = flavor_mam.15 days = 1 }} }} }}
	}}
}}
"""

# Has variables: expedition_name
expedition_success_confirmation = """\
	option = {{
		name = MEC_Expeditions.expedition_success
		goto = MEC_Expedition_Target_Province
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:successful expedition to:{expedition_name}:[MEC_Expedition_Target_Province.GetName]"
		add_prestige = 3
	}}
}}
"""

# Has variables: event_num, expedition_name
expedition_total_failure_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes

	option = {{
		name = MEC_Expeditions.total_failure
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:expedition totally failed:{expedition_name}"
		ai_chance = {{
			factor = 1
		}}
		add_prestige = -3
	}}
}}
"""

# Has variables: event_num, expedition_name
expedition_map_failure_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes

	option = {{
		name = MEC_Expeditions.map_failure
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:expedition map failed:{expedition_name}"
		ai_chance = {{
			factor = 1
		}}
		add_prestige = -1
		hidden_effect = {{
			expedition_provs.{expedition_name}_vision = {{ # Note this can cause crashes if the prov group has invalid province numbers
				discover_country = ROOT
			}}
		}}
	}}
}}
"""

# Has variables: event_num, expedition_name
expedition_trade_failure_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes

	option = {{
		name = MEC_Expeditions.trade_failure
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:expedition trade failed:{expedition_name}"
		ai_chance = {{
			factor = 1
		}}
		add_treasury = 20
		hidden_effect = {{
			expedition_provs.{expedition_name}_vision = {{ # Note this can cause crashes if the prov group has invalid province numbers
				discover_country = ROOT
			}}
		}}
	}}
}}
"""

# Has variables: event_num, expedition_name
expedition_no_attack_failure_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes

	option = {{
		name = MEC_Expeditions.no_attack_failure
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:expedition no attack failed:{expedition_name}"
		ai_chance = {{
			factor = 1
		}}
		add_prestige = -1
		hidden_effect = {{
			expedition_provs.{expedition_name}_vision = {{ # Note this can cause crashes if the prov group has invalid province numbers
				discover_country = ROOT
			}}
		}}
	}}
}}
"""

# Has variables: event_num, expedition_name, more_info_event_num
expedition_decision_events_frame = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes
	
	immediate = {{
		hidden_effect = {{
			expedition_provs.{expedition_name} = {{
				MEC_Expeditions_defence_calc_effect = yes
			}}
		}}
	}}
	
	option = {{
		name = MEC_Expeditions.more_info
		highlight = yes
		set_country_flag = MEC_Expeditions_decision_event_{event_num}
		country_event = {{
			id = MEC_Expeditions.{more_info_event_num}
		}}
		ai_chance = {{
			factor = 0
		}}
	}}
	option = {{
		name = MEC_Expeditions.report
		#log = "MEC_Expeditions:[GetYear]:[Root.GetName]:picked decision event for:{expedition_name}:If that is an AI it is a bug."		
		ai_chance = {{
			factor = 1
		}}
	}}
}}
"""

# Has variables: event_num
expedition_decision_info_event_frame_top = """\
country_event = {{
	id = MEC_Expeditions.{event_num}
	title = MEC_Expeditions.{event_num}.title
	desc = MEC_Expeditions.{event_num}.desc
	picture = TRADEGOODS_eventPicture
	is_triggered_only = yes

	option = {{
		name = MEC_Expeditions.back
		ai_chance = {{
			factor = 1
		}}
"""

expedition_decision_info_event_frame_bottom = """\
	}
	option = {
		name = MEC_Expeditions.close
		ai_chance = {
			factor = 1
		}
"""

python_generated_file_warning = """\
############################################################################################################
###############################       DO NOT MANUALLY EDIT THIS FILE    ####################################
############################################################################################################

############################################################################################################
##################  THIS FILE GENERATED BY PYTHON SCRIPT MEC_Expeditions_Writer.py  ########################
############################################################################################################
"""

# Get the province ids from the province groups
provincegroups = Path('map/provincegroup.txt').read_text(encoding='cp1252')
no_comments_pgs = re.sub('#.*', '', provincegroups)  # Get rid of comments
split_pgs = re.split(r'\n\s*expedition_provs.', no_comments_pgs)[1:]  # Split on the expedition province groups

for pg in split_pgs:
    name = re.findall(r'^(.*?)(?:[\s*=#])', pg)[0]  # Get the expedition name
    pg = re.sub(r'.*\{', '', re.sub(r'}.*', '', pg, flags=re.DOTALL), flags=re.DOTALL)  # Get string between brackets
    ids = re.findall(r'\d+', pg, flags=re.DOTALL)  # Pull out the province ids and put in list

    ids = [int(i) for i in ids]  # Convert strings to ints
    for id in ids:
        assert 0 <= id <= 10000, "Must be valid province id"
    assert len(set(ids)) == len(ids), f"Shouldn't have duplicate ids in {name}"

    for expedition in expeditions_list:
        if name == expedition.name:
            assert len(expedition.target_provinces) == 0, "Should only be added once"
            expedition.target_provinces += ids

# Check expeditions have target provinces
for expedition in expeditions_list:
    assert len(expedition.target_provinces) != 0, "Every expedition should have some target provinces"

# Overwrite the modifier file
with open(Path('common/event_modifiers/MEC-Expeditions_modifiers.txt'), 'w', encoding='cp1252') as modifiers:
    modifiers.write(python_generated_file_warning + '\n')
    for expedition in expeditions_list:
        modifiers.write(f'\nMEC_Modifier_Expedition_{expedition.name} = {{\n}}\n')
        modifiers.write(f'\nMEC_Modifier_Expedition_Failed_{expedition.name} = {{\n}}\n')

# Overwrite the decision file
with open(Path('decisions/MEC-Expeditions_decisions.txt'), 'w', encoding='cp1252') as decisions:
    decisions.write(python_generated_file_warning + '\n')

    # Main decision that highlights all provinces and toggles other decisions
    decisions.write(decisions_frame_top)
    for expedition in expeditions_list:
        decisions.write(f'\t\t\t\tprovince_group = expedition_provs.{expedition.name}\n')
    decisions.write(decisions_frame_bottom)

    decisions.write(decision_toggle_expeditions)
    decisions.write(decision_toggle_always_fight)

    # Decisions for each expedition to highlight their provinces
    for index, expedition in enumerate(expeditions_list):
        decisions.write(f"\tMEC_Expeditions_Decision_{expedition.name} = {{\n\t\tmajor = yes\n\t\tpotential = {{\n\t\t\thas_country_flag = MEC_Expeditions_Show_Decisions\n\t\t}}\n")
        decisions.write(f"\t\tprovinces_to_highlight = {{\n\t\t\tprovince_group = expedition_provs.{expedition.name}\n\t\t}}\n")
        decisions.write("\t\tallow = {\n\t\t\talways = yes\n\t\t}\n")
        decisions.write(f"\t\teffect = {{\n\t\t\tcountry_event = {{\n\t\t\t\tid = MEC_Expeditions.{str(expedition_decision_events_start_number + index).zfill(3)}\n\t\t\t}}\n\t\t}}\n")
        decisions.write("\t\tai_will_do = {\n\t\t\tfactor = 0\n\t\t}\n\t}\n")

    decisions.write('}\n')

# Overwrite the scripted effects file
with open(Path('common/scripted_effects/MEC-Expeditions_effects.txt'), 'w', encoding='cp1252') as effects:
    effects.write(python_generated_file_warning + '\n')

    effects.write(province_defence_calculation + '\n')

# Overwrite the scripted triggers file
with open(Path('common/scripted_triggers/MEC-Expeditions_triggers.txt'), 'w', encoding='cp1252') as triggers:
    triggers.write(python_generated_file_warning + '\n')

    triggers.write("# Provinces are eligible expedition targets if neither you nor your subjects own them, and you don't have a truce or alliance with the owner.\n")
    triggers.write("MEC_Expeditions_eligible_province_trigger = {\n\tAND = {\n")
    triggers.write("\t\tNOT = {\n\t\t\tcountry_or_vassal_holds = ROOT\n\t\t}\n\t\tNOT = {\n\t\t\towner = {\n\t\t\t\tROOT = {\n\t\t\t\t\ttruce_with = PREV\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t\tNOT = {\n\t\t\towner = {\n\t\t\t\toverlord_of = ROOT\n\t\t\t}\n\t\t}\n")
    triggers.write("\t\tNOT = {\n\t\t\towner = {\n\t\t\t\tOR = {\n\t\t\t\t\talliance_with = ROOT\n\t\t\t\t\toverlord = {\n\t\t\t\t\t\talliance_with = ROOT\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n\n")

    for expedition in expeditions_list:
        triggers.write(f"MEC_Expeditions_available_{expedition.name}_trigger = {{ # {expedition.localized_name} Expedition Availability Conditions\n\tAND = {{\n")
        triggers.write(f"\t\texpedition_provs.{expedition.name} = {{\n\t\t\tMEC_Expeditions_eligible_province_trigger = yes\n\t\t}}\n")
        triggers.write(f"\t\tOR = {{ # Dip tech requirements based on capital location in trade node\n")
        current_nodes = [False]
        for (node, tech) in sorted(expedition.node_tech_reqs, key=lambda x: x[1], reverse=True):
            if tech == current_nodes[0]:
                current_nodes.append(node)
            elif current_nodes[0] == False:  # First time through don't print
                current_nodes.clear()
                current_nodes.append(tech)
                current_nodes.append(node)
            else:
                triggers.write(f"\t\t\tAND = {{\n\t\t\t\tdip_tech = {current_nodes[0]}\n\t\t\t\tcapital_scope = {{\n\t\t\t\t\tOR = {{\n")
                for trade_node in current_nodes[1:]:
                    triggers.write(f"\t\t\t\t\t\tprovince_group = tradenode_{trade_nodes[trade_node]} # {trade_node}\n")
                current_nodes.clear()
                current_nodes.append(tech)
                current_nodes.append(node)
                triggers.write(f"\t\t\t\t\t}}\n\t\t\t\t}}\n\t\t\t}}\n")
        triggers.write(f"\t\t\tAND = {{\n\t\t\t\tdip_tech = {current_nodes[0]}\n\t\t\t\tcapital_scope = {{\n\t\t\t\t\tOR = {{\n")
        for trade_node in current_nodes[1:]:
            triggers.write(f"\t\t\t\t\t\tprovince_group = tradenode_{trade_nodes[trade_node]} # {trade_node}\n")
        triggers.write("\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n\n")

# Overwrite the custom localization file
with open(Path('customizable_localization/MEC-Expeditions_customloc.txt'), 'w', encoding='cp1252') as custom_loc:
    custom_loc.write(python_generated_file_warning + '\n\n')
    custom_loc.write('defined_text = {\n\tname = MEC_Expeditions_Decision_tradenode\n\n')

    # Custom trigger for every trade node describing when you unlock expeditions
    for trade_node in expedition_unlocks:
        custom_loc.write(f'\ttext = {{\n\t\tlocalisation_key = MEC_Expeditions_Decision_{str(trade_node).replace(" ", "_")}\n')
        custom_loc.write("\t\ttrigger = {\n")
        custom_loc.write(f'\t\t\tcapital_scope = {{\n\t\t\t\tprovince_group = tradenode_{trade_nodes[trade_node]} # {trade_node}\n\t\t\t}}\n\t\t}}\n\t}}\n')
    custom_loc.write("}\n")

    # Custom loc for info events from decisions
    custom_loc.write('defined_text = {\n\tname = MEC_Expeditions_Decision_Event_Info\n\trandom = no\n\n')  # random = no makes it stop at first valid one
    custom_loc.write('\ttext = {\n\t\tlocalisation_key = MEC_Expeditions_Decision_Event_Info_undiscovered\n\t\ttrigger = {\n\t\t\tNOT = {\n\t\t\t\thas_discovered = FROM\n\t\t\t}\n\t\t}\n\t}\n')
    custom_loc.write('\ttext = {\n\t\tlocalisation_key = MEC_Expeditions_Decision_Event_Info_uncolonized\n\t\ttrigger = {\n\t\t\tis_empty = yes\n\t\t}\n\t}\n')
    custom_loc.write('\ttext = {\n\t\tlocalisation_key = MEC_Expeditions_Decision_Event_Info_colony\n\t\ttrigger = {\n\t\t\tis_colony = yes\n\t\t}\n\t}\n')
    custom_loc.write('\ttext = {\n\t\tlocalisation_key = MEC_Expeditions_Decision_Event_Info_owned\n\t\ttrigger = {\n\t\t\talways = yes\n\t\t}\n\t}\n')
    custom_loc.write("}\n")

# Overwrite the event file
with open(Path('events/MEC-Expeditions.txt'), 'w', encoding='cp1252') as events:
    with open(Path('localisation/MEC-Expeditions_l_english.yml'), 'w', encoding='utf-8-sig') as loc:
        loc.write("l_english:\n\n")
        loc.write(python_generated_file_warning + '\n')

        # Province groups localization
        loc.write(' # Province Group Localizations\n')
        for expedition in expeditions_list:
            loc.write(f' expedition_provs.{expedition.name}: "{expedition.localized_name} Expedition Target"\n')
            loc.write(f' expedition_provs.{expedition.name}_vision: "{expedition.localized_name} Expedition Gives Vision"\n')
        loc.write('\n')

        # Opinion modifier localization
        loc.write(' # Opinion Modifier\n')
        loc.write(' MEC_Expeditions_taken_province: "Took Province by Expedition"\n\n')

        # Write the decision localizations
        # Main decision localization
        loc.write(' # Expedition Decision\n')
        loc.write(' MEC_Expeditions_Decision_desc: "[Root.MEC_Expeditions_Decision_tradenode]"\n')
        loc.write(' MEC_Expeditions_Decision_Effect: "Toggle showing decisions for every expedition which allow province highlighting of only their provinces and tell when each trade node unlocks that expedition."\n')
        loc.write(' MEC_Expeditions_Decision_Highlight_All: "Click to highlight all provinces that are targeted by any expedition."\n')
        level_locations = {}  # Used for alphabetizing locations per level
        for trade_node in expedition_unlocks:
            loc.write(f' MEC_Expeditions_Decision_{str(trade_node).replace(" ", "_")}: "Based on our capital location in {trade_node} trade node, we will be able to send expeditions to these locations when we reach the corresponding §Ydiplomatic technology§! levels:')
            for (location, level) in expedition_unlocks[trade_node]:
                level_locations.setdefault(level, [])
                level_locations.get(level).append(location)
            for level in sorted(level_locations.keys()):
                loc.write(f'\\n§Y{level}§!: ' + ', '.join(sorted(level_locations.get(level))))
            level_locations.clear()
            loc.write('"\n')
        # Expedition specific decision localizations
        for expedition in expeditions_list:
            loc.write(f' MEC_Expeditions_Decision_{expedition.name}_desc: "This expedition can be unlocked by countries with capitals in the following trade nodes at the corresponding §Ydiplomatic technology§! levels:')
            current_level = 0
            for (location, level) in expedition.node_tech_reqs:
                level_locations.setdefault(level, [])
                level_locations.get(level).append(location)
            for level in sorted(level_locations.keys()):
                loc.write(f'\\n§Y{level}§!: ' + ', '.join(sorted(level_locations.get(level))))
            level_locations.clear()
            loc.write('"\n')
        loc.write('\n')

        # Pause Expeditions Toggle Decision Localizations
        loc.write(' MEC_Expeditions_Decision_toggle_expeditions_desc: "Enable or disable your country getting the event for sending expeditions."\n')
        loc.write(' MEC_Expeditions_Decision_toggle_expeditions_stop: "Stop getting the event for sending expeditions."\n')
        loc.write(' MEC_Expeditions_Decision_toggle_expeditions_restart: "Restart getting the event for sending expeditions."\n')

        # Always Fight Expeditions Toggle Decision Localizations
        loc.write(' MEC_Expeditions_Decision_toggle_always_fight_desc: "Set response to expeditions landing in your provinces."\n')
        loc.write(' MEC_Expeditions_Decision_toggle_always_fight_no: "Have a choice in responding to expeditions. Expedition landing event will show."\n')
        loc.write(' MEC_Expeditions_Decision_toggle_always_fight_yes: "Always fight off expeditions. Expedition landing event will be skipped."\n')

        # Write the modifier localizations
        loc.write("\n # Expedition Country Modifiers\n")
        for expedition in expeditions_list:
            loc.write(
                f' MEC_Modifier_Expedition_{expedition.name}: "Ongoing expedition to {expedition.localized_name}"\n')

        events.write("namespace = MEC_Expeditions\n\n")
        events.write(python_generated_file_warning + '\n\n')

        # Write the Neighboring Colonization event
        events.write(neighboring_colonization_event + '\n')
        loc.write('\n # Neighboring Colonization event\n')
        loc.write(' MEC_Expeditions.002.name: "Expansion into [neighbor_province.GetName]"\n')
        loc.write(' MEC_Expeditions.002.desc: "Some of our countrymen have long ventured into the uncolonized borderland of [neighbor_province.GetName]. Recently they made an organized effort to become permanently established there and properly integrate it into our country."\n')
        loc.write(' MEC_Expeditions.002.opt: "We shall now call it one of our provinces."\n')

        # Write the Select Expedition section header
        events.write(hash_line)
        events.write(
            "#####################################      Select Expedition       #########################################\n")
        events.write(hash_line + '\n')

        # Write the select expedition event
        # Loops through every expedition writing an option for it and localization
        events.write(select_expedition_frame_top.format(event_num=str(menu_event_number).zfill(3)))
        loc.write('\n # Select Expedition Menu Event')
        loc.write(
            '\n MEC_Expeditions.{event_num}.name: "Select Expedition"\n'.format(event_num=str(menu_event_number).zfill(3)))
        loc.write(
            f' MEC_Expeditions.{str(menu_event_number).zfill(3)}.desc: "We are able to send expeditions to establish our nation far from our capital. This enables us to expand our colonization and trade efforts. While we can make estimates for our chances of success to uncolonized territory, '
            f'if our expeditions arrive at already owned land their success will depend on if our military technology is superior enough against the locals as well as what defenses they have, how many trained men they have, and the size of the province. We would expect to hear back from our expedition within a year."\n')
        loc.write(f' MEC_Expeditions.{str(menu_event_number).zfill(3)}.dont: "Don\'t send an expedition."\n')

        events.write(
            "\ttrigger = {\n\t\tOR = {\n\t\t\thas_idea = exploration_ideas_3\n\t\t\thas_country_modifier = can_colonize_country_modifier\n\t\t}\n\t\tmax_sailors = 1500\n\t\tNOT = {\n\t\t\thas_country_flag = MEC_Expeditions_paused\n\t\t}\n\t\tnum_of_ports = 1\n\t\tOR = { # Has an expedition available\n")
        for expedition in expeditions_list:
            events.write(f"\t\t\tMEC_Expeditions_available_{expedition.name}_trigger = yes\n")
        events.write("\t\t}\n\t}\n\n")
        events.write('\timmediate = {\n\t\thidden_effect = {\n\t\t\tROOT = {\n\t\t\t\tsubtract_key = { lhs = tech_mil value = 5 }\n\t\t\t}\n\t\t}\n\t}\n\n')
        events.write(f"\toption = {{ # AI should take when no expedition available\n\t\tname = MEC_Expeditions.{str(menu_event_number).zfill(3)}.dont\n\t\tai_chance = {{\n\t\t\tfactor = 0.1\n\t\t}}\n\t}}\n\n")

        clr_all_sent_flags = ''
        for expedition in expeditions_list:
            clr_all_sent_flags += f"\t\t\tclr_country_flag = MEC_Expeditions_sent_{expedition.name}\n"

        for index, expedition in enumerate(expeditions_list):
            events.write(f"\t# Option for repeating sending Expedition to {expedition.localized_name}\n")
            events.write(select_expedition_option_repeat_frame_top.format(event_num=str(menu_event_number).zfill(3), expedition_name=expedition.name, ai_base_chance=expedition.ai_preference))

            if expedition.target_type == 'Jumping Node':
                events.write(select_expedition_option_frame_bottom_jumping_node.format(expedition_name=expedition.name))
            if expedition.target_type == 'Colonial Node':
                events.write(select_expedition_option_frame_bottom_colonial_node.format(expedition_name=expedition.name))
            if expedition.target_type == 'Chinese Mainland':
                events.write(select_expedition_option_frame_bottom_chinese_mainland.format(expedition_name=expedition.name))
            events.write(select_expedition_option_frame_TN_link_check_top)
            for i, node_name in enumerate(expedition.associated_TN):
                node_number = trade_nodes[node_name]
                events.write(select_expedition_option_frame_TN_link_check_inside.format(TN=node_number))
            events.write("\t\t\t}\n")

            events.write(select_expedition_option_frame_bottom.format(expedition_name=expedition.name,
                                                                      event_num_arrival=str(expedition_arrival_start_number + index).zfill(3), event_num_total_failure=str(expedition_total_failure_start_number + index).zfill(3),
                                                                      event_num_map_failure=str(expedition_map_failure_start_number + index).zfill(3),
                                                                      event_num_trade_failure=str(expedition_trade_failure_start_number + index).zfill(3), expedition_duration=expedition_duration, clr_all_sent_flags=''))  # Repeat 0 AI chance
            loc.write(f' MEC_Expeditions.{str(menu_event_number).zfill(3)}.{expedition.name}_repeat: "Send another expedition to {expedition.localized_name}"\n')

        for index, expedition in enumerate(expeditions_list):
            events.write(f"\t# Option for sending Expedition to {expedition.localized_name}\n")
            events.write(select_expedition_option_regular_frame_top.format(event_num=str(menu_event_number).zfill(3), expedition_name=expedition.name, ai_base_chance=expedition.ai_preference))

            if expedition.target_type == 'Jumping Node':
                events.write(select_expedition_option_frame_bottom_jumping_node.format(expedition_name=expedition.name))
            if expedition.target_type == 'Colonial Node':
                events.write(select_expedition_option_frame_bottom_colonial_node.format(expedition_name=expedition.name))
            if expedition.target_type == 'Chinese Mainland':
                events.write(select_expedition_option_frame_bottom_chinese_mainland.format(expedition_name=expedition.name))
            events.write(select_expedition_option_frame_TN_link_check_top)
            for i, node_name in enumerate(expedition.associated_TN):
                node_number = trade_nodes[node_name]
                events.write(select_expedition_option_frame_TN_link_check_inside.format(TN=node_number))
            events.write("\t\t\t}\n")
            if expedition.target_type == 'Colonial Node':
                events.write(select_expedition_option_claim_frame.format(expedition_name=expedition.name))
            events.write(select_expedition_option_frame_bottom.format(expedition_name=expedition.name,
                                                                      event_num_arrival=str(expedition_arrival_start_number + index).zfill(3), event_num_total_failure=str(expedition_total_failure_start_number + index).zfill(3),
                                                                      event_num_map_failure=str(expedition_map_failure_start_number + index).zfill(3),
                                                                      event_num_trade_failure=str(expedition_trade_failure_start_number + index).zfill(3), expedition_duration=expedition_duration, ai_base_chance=expedition.ai_preference, clr_all_sent_flags=clr_all_sent_flags))

            loc.write(f' MEC_Expeditions.{str(menu_event_number).zfill(3)}.{expedition.name}: "Send the expedition to {expedition.localized_name}"\n')

        events.write('\tafter = {\n\t\tif = {\n\t\t\tlimit = {\n\t\t\t\tNOT = {\n\t\t\t\t\thas_idea = colonialism_ideas_1\n\t\t\t\t}\n\t\t\t}\n\t\t\tset_country_flag = MEC_Expeditions_skip_year\n\t\t}\n')
        events.write('\t\tROOT = {change_key = { lhs = tech_mil value = 5 }}\n\t}\n}\n')
        # Write the Expedition Arrival section header
        events.write(hash_line)
        events.write(
            "##################################        Expedition Arrival       #########################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition and write arrival events for each
        loc.write("\n # Expedition Arrivals\n")
        loc.write(' MEC_Expeditions.arrival: "Okay."\n')

        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Arrivals of Expedition to {expedition.localized_name}\n")
            events.write(expedition_arrival_frame.format(event_num=str(expedition_arrival_start_number + index).zfill(3), event_num_landing=str(expedition_landing_start_number + index).zfill(3), expedition_name=expedition.name, event_num_total_failure=str(expedition_total_failure_start_number +
                                                                                                                                                                                                                                                                index).zfill(3),
                                                         landing_success='\t\t\t\t\t'.join(landing_success.format(
                                                             event_num_success=str(
                                                                 expedition_success_start_number + index).zfill(3), event_num_total_failure=str(expedition_total_failure_start_number + index).zfill(3),
                                                             expedition_name=expedition.name, event_num_no_attack_failure=str(expedition_no_attack_failure_start_number + index).zfill(3)).splitlines(True))))
            loc.write(f' MEC_Expeditions.{str(expedition_arrival_start_number + index).zfill(3)}.title: "Expedition from [From.GetName]"\n')
            loc.write(f' MEC_Expeditions.{str(expedition_arrival_start_number + index).zfill(3)}.desc: "This event is supposed to be hidden. If you are seeing it please report this bug."\n')

        # Write the Expedition Landing section header
        events.write(hash_line)
        events.write(
            "##################################        Expedition Landings       #########################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition and write landing events for each
        loc.write("\n # Expedition Landings\n")
        loc.write(' MEC_Expeditions.accept_trade_fort: "We shall sell them the province."\n')
        loc.write(' MEC_Expeditions.reject_trade_fort: "Try to fight them off! We don\'t accept."\n')
        loc.write(' MEC_Expeditions.always_reject_trade_fort: "Try to fight them off, this time and always! (Can change via decision)"\n')
        loc.write(' MEC_Expeditions.colony: "You shouldn\'t be seeing this option. Please report the bug."\n')

        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Landings of Expedition to {expedition.localized_name}\n")
            events.write(expedition_landing_frame.format(event_num=str(expedition_landing_start_number + index).zfill(3), event_num_success=str(expedition_success_start_number + index).zfill(3), expedition_name=expedition.name, landing_success='\t\t'.join(landing_success.format(
                event_num_success=str(
                    expedition_success_start_number + index).zfill(3), event_num_total_failure=str(expedition_total_failure_start_number + index).zfill(3),
                expedition_name=expedition.name, event_num_no_attack_failure=str(expedition_no_attack_failure_start_number + index).zfill(3)).splitlines(True))))
            loc.write(f' MEC_Expeditions.{str(expedition_landing_start_number + index).zfill(3)}.title: "Expedition from [From.GetName]"\n')
            loc.write(f' MEC_Expeditions.{str(expedition_landing_start_number + index).zfill(3)}.desc: "Foreigners have arrived wanting to setup a trading fort on our our province of [Root.GetName]. This would effectively give them control of the province. They offer to pay for the province, '
                      f'but our diplomatic advisor suspects that if we don\'t accept, they will try to take it by force anyway. Our military advisor estimates that if it comes down to a fight, we have a [GV_MEC_Expeditions_Comparison] out of 10 chance of losing the province."\n')

        # Write the Expedition Success section header
        events.write(hash_line)
        events.write(
            "##################################        Expedition Success       #########################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition writing expedition success events for each
        loc.write("\n # Successful Expeditions\n")
        loc.write(' MEC_Expeditions.expedition_success: "Great. We have a new province."\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Success of Expedition to {expedition.localized_name}\n")
            events.write(expedition_success_frame.format(event_num=str(expedition_success_start_number + index).zfill(3),
                                                         expedition_name=expedition.name))
            if expedition.name in can_trigger_MAM_event_15:
                events.write(expedition_success_confirmation_MAM_event_15.format(expedition_name=expedition.name))
            else:
                events.write(expedition_success_confirmation.format(expedition_name=expedition.name))
            loc.write(
                f' MEC_Expeditions.{str(expedition_success_start_number + index).zfill(3)}.title: "Expedition to {expedition.localized_name} Successful at [MEC_Expedition_Target_Province.GetName]"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_success_start_number + index).zfill(3)}.desc: "We have heard back from the expedition to {expedition.localized_name}. They have established a settlement at [MEC_Expedition_Target_Province.GetName]. Since they also control the surrounding area they are '
                f'asking for recognition as a province."\n')

        # Write the Expedition Failure section header
        events.write(hash_line)
        events.write(
            "################################        Expedition Total Failure       #######################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition writing expedition failure events for each
        loc.write("\n # Expedition Total Failure\n")
        loc.write(' MEC_Expeditions.total_failure: "This reflects poorly on us."\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Failure of Expedition to {expedition.localized_name}\n")
            events.write(expedition_total_failure_frame.format(event_num=str(expedition_total_failure_start_number + index).zfill(3),
                                                               expedition_name=expedition.name))
            loc.write(
                f' MEC_Expeditions.{str(expedition_total_failure_start_number + index).zfill(3)}.title: "Expedition to {expedition.localized_name} Lost at Sea"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_total_failure_start_number + index).zfill(3)}.desc: "A prominent trader has been spreading word that since we haven\'t heard back from our expedition to {expedition.localized_name} for so long that we can only assume it has failed '
                f'completely."\n')

        # Write the Expedition Failure section header
        events.write(hash_line)
        events.write(
            "################################        Expedition Map Failure       #######################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition writing expedition failure events for each
        loc.write("\n # Expedition Map Failure\n")
        loc.write(' MEC_Expeditions.map_failure: "That\'s better than nothing."\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Failure of Expedition to {expedition.localized_name}\n")
            events.write(expedition_map_failure_frame.format(event_num=str(expedition_map_failure_start_number + index).zfill(3),
                                                             expedition_name=expedition.name))
            loc.write(
                f' MEC_Expeditions.{str(expedition_map_failure_start_number + index).zfill(3)}.title: "Expedition to {expedition.localized_name} Only Got Maps"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_map_failure_start_number + index).zfill(3)}.desc: "A ship returned from our expedition to {expedition.localized_name}! However, they reported they were unsuccessful in establishing a settlement and barely made it back. Though they did bring '
                f'back maps of the region."\n')

        # Write the Expedition Failure section header
        events.write(hash_line)
        events.write(
            "################################        Expedition Trade Failure       #######################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition writing expedition failure events for each
        loc.write("\n # Expedition Trade Failure\n")
        loc.write(' MEC_Expeditions.trade_failure: "Well at least they got something."\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Failure of Expedition to {expedition.localized_name}\n")
            events.write(expedition_trade_failure_frame.format(event_num=str(expedition_trade_failure_start_number + index).zfill(3),
                                                               expedition_name=expedition.name))
            loc.write(
                f' MEC_Expeditions.{str(expedition_trade_failure_start_number + index).zfill(3)}.title: "Expedition to {expedition.localized_name} Got Maps and Goods"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_trade_failure_start_number + index).zfill(3)}.desc: "A ship returned from our expedition to {expedition.localized_name}! However, they reported they were unsuccessful in establishing a settlement. Though they did bring back a small amount from '
                f'trading and maps of the region."\n')

        # Write the Expedition Failure section header
        events.write(hash_line)
        events.write(
            "################################        Expedition No Attack Failure       #######################################\n")
        events.write(hash_line + '\n')

        # Loop through every expedition writing expedition failure events for each
        loc.write("\n # Expedition No Attack Failure\n")
        loc.write(' MEC_Expeditions.no_attack_failure: "That is unfortunate."\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Failure of Expedition to {expedition.localized_name}\n")
            events.write(expedition_no_attack_failure_frame.format(event_num=str(expedition_no_attack_failure_start_number + index).zfill(3),
                                                                   expedition_name=expedition.name))
            loc.write(
                f' MEC_Expeditions.{str(expedition_no_attack_failure_start_number + index).zfill(3)}.title: "Expedition to {expedition.localized_name} Didn\'t Find Opportunity"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_no_attack_failure_start_number + index).zfill(3)}.desc: "A ship returned from our expedition to {expedition.localized_name}! However, they reported they were unsuccessful in establishing a settlement. They found people settled in each '
                f'province they checked who seemed too strong for us to be able to grab our own foothold. Though they did bring back maps of the region."\n')

        # Write the Expedition Decision Events section header
        events.write(hash_line)
        events.write(
            "################################        Expedition Decision Events      #######################################\n")
        events.write(hash_line + '\n')

        # Localization for options for these events
        loc.write("\n # Expedition Decision Events\n")
        loc.write(' MEC_Expeditions.more_info: "What does this mean?"\n')
        loc.write(' MEC_Expeditions.report: "Thanks for the report."\n')
        loc.write(' MEC_Expeditions.back: "Back."\n')
        loc.write(' MEC_Expeditions.close: "Close."\n')

        # Loop through every expedition writing expedition decision events for each
        for index, expedition in enumerate(expeditions_list):
            events.write(f"# Info on Expeditions to {expedition.localized_name}\n")
            events.write(expedition_decision_events_frame.format(event_num=str(expedition_decision_events_start_number + index).zfill(3),
                                                                 expedition_name=expedition.name, more_info_event_num=str(expedition_decision_events_start_number + len(expeditions_list)).zfill(3)))
            loc.write(
                f' MEC_Expeditions.{str(expedition_decision_events_start_number + index).zfill(3)}.title: "Info for Expeditions to {expedition.localized_name}"\n')
            loc.write(
                f' MEC_Expeditions.{str(expedition_decision_events_start_number + index).zfill(3)}.desc: "')
            for id in expedition.target_provinces:
                loc.write(f'[{id}.MEC_Expeditions_Decision_Event_Info]\\n')
            loc.write('"\n')
        events.write(expedition_decision_info_event_frame_top.format(event_num=str(expedition_decision_events_start_number + len(expeditions_list)).zfill(3)))
        events.write('\t\ttrigger_switch = {\n\t\t\ton_trigger = has_country_flag\n')
        for index, expedition in enumerate(expeditions_list):
            events.write(f'\t\t\tMEC_Expeditions_decision_event_{str(expedition_decision_events_start_number + index).zfill(3)} = {{\n\t\t\t\tclr_country_flag = MEC_Expeditions_decision_event_'
                         f'{str(expedition_decision_events_start_number + index).zfill(3)}\n\t\t\t\tcountry_event = {{\n\t\t\t\t\tid = MEC_Expeditions.{str(expedition_decision_events_start_number + index).zfill(3)}\n\t\t\t\t}}\n\t\t\t}}\n')
        events.write('\t\t}\n')
        events.write(expedition_decision_info_event_frame_bottom)

        for index, expedition in enumerate(expeditions_list):
            events.write(f'\t\tclr_country_flag = MEC_Expeditions_decision_event_{str(expedition_decision_events_start_number + index).zfill(3)}\n')
        events.write('\t}\n}\n\n')
        loc.write(' MEC_Expeditions_Decision_Event_Info_undiscovered: "Undiscovered province"\n')
        loc.write(' MEC_Expeditions_Decision_Event_Info_uncolonized: "[This.GetName] (Uncolonized) Harbour [GV_Tmp_0] Natural Feature [GV_Tmp_1] Total [GV_Tmp_9]"\n')
        loc.write(' MEC_Expeditions_Decision_Event_Info_colony: "[This.GetName] ([This.Owner.GetName]) Mil Tech [GV_Tmp_0] Def [GV_Tmp_1] Colony [GV_Tmp_2] MP [GV_Tmp_3] Size [GV_Tmp_4] Total [GV_Tmp_9]"\n')
        loc.write(' MEC_Expeditions_Decision_Event_Info_owned: "[This.GetName] ([This.Owner.GetName]) Mil Tech [GV_Tmp_0] Def [GV_Tmp_1] MP [GV_Tmp_3] Size [GV_Tmp_4] Total [GV_Tmp_9]"\n')

        loc.write(f' MEC_Expeditions.{str(expedition_decision_events_start_number + len(expeditions_list)).zfill(3)}.title: "Expeditions Detailed Info"\n')
        loc.write(f' MEC_Expeditions.{str(expedition_decision_events_start_number + len(expeditions_list)).zfill(3)}.desc:')
        loc.write(""""\
When expeditions are sent they have a 40% chance of successful landing at their target area, which can be increased to 80% with the first colonialism idea. Otherwise they \
get one of the failure options which brings back nothing, maps, or maps and some ducats.\\nOnce it is determined an expedition successfully landed there is a calculation for which province it landed at, which randomly loops through a bunch of provinces in the target area to evaluate their \
score and picks the one with the lowest score.\\nUncolonized provinces will be picked before owned provinces, with their scores determined by their rank of habour and natural feature. If all the provinces are owned then the owner of the province with the lowest score will get an event with the \
option \
to \
sell the province or defend it. If they choose to defend it then the chance of the expedition sender taking the province is their military tech level minus the province's defensive score divided by 10.\\nThe province's defensive score is calculated by mil tech, plus defensive bonus which \
consists of 2 + 2 * fort level, \
minus 5 if colony, plus bonus depending on sum of taxed manpower in province by the state and all of the elites, plus bonus based on size of the province.\\nIf the expedition sender has mil tech 20 and the province defensive score is 15, and the owner decides to defend, \
the sender would have 50% chance of taking \
the province after landing. It is not directly 50% after landing because at worse odds owners are more likely to choose to sell the province than try to defend. Thus a 5 point advantage actually gives the sender approximately 64% chance of gaining a province after successfully landing."\n""")

# file = open('wiki.txt', 'w+')
#
# for expedition in expeditions_list:
#     tabletext = """
# ==={}===
# {| class="mildtable sortable" style="width:100%"
# ! style="width:150px" class="unsortable" | Trade Node
# ! style="width:50px" | Tech Requirement
# """.format(expedition.expedition_name)
#     for (trade_node,tech) in expedition.node_tech_reqs:
#         tabletext += """
# |-
#
# |
# {}
# |
# {}
# |
# """.format(trade_node, tech)
#     tabletext += "}\n"
#     file.write(tabletext)
# file.close()

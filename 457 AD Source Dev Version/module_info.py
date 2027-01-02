
# Point export_dir to the folder you will be keeping your module
# Make sure you use forward slashes (/) and NOT backward slashes (/)

#export_dir = "E:/Mount&Blade Warband/Modules/Diplomacy/"

#export_dir = "test/"
#export_dir = "C:/Program Files/Mount&Blade/Modules/Native/"
export_dir = "C:/Program Files (x86)/Steam/steamapps/common/MountBlade Warband/Modules/457AD/"
#export_dir = "C:/Program Files (x86)/Steam/steamapps/common/MountBlade Warband/Modules/457AD_Beta/"

# Imported by the module compiler. Verification runs only on direct invocation.
if __name__ == "__main__":
    """Optional Python 3 checks of compiled Warband exports.
    Interpret only the numeric operations used by this module's faith scripts.
    String rendering, messages, and the engine itself are outside this test.
    """
    from pathlib import Path
    import sys

    if len(sys.argv) != 3 or sys.argv[1] != "--verify" or not __debug__:
        sys.exit("Run python3 module_info.py --verify EXPORT_DIRECTORY with assertions enabled")
    out = Path(sys.argv[2])
    def lines(name):
        return (out / (name + '.txt')).read_text(encoding='latin1').splitlines()

    factions = lines('factions')
    count = int(factions[1])
    assert 85 <= count <= 128
    assert 'fac_adovacrius_host' in factions[2 + 84*2].split()
    assert all(len(row.split()) == count for row in factions[3::2])

    data = lines('scripts')
    names = [line.split()[0] for line in data[2::2]]
    def operations(name):
        tokens = iter(map(int, data[3 + names.index(name)*2].split()))
        for _ in range(next(tokens)):
            op, n = next(tokens), next(tokens)
            yield op, [next(tokens) for _ in range(n)]
        assert not list(tokens)

    neutral = next(i for i in range(count) if 'fac_neutral' in factions[2+2*i].split())
    sites = {row[3]:int(row[2]) for row in map(str.split,lines('parties'))
             if len(row)>8 and row[3].startswith('p_religious_site_') and int(row[8])==neutral}
    expected = [0,0,0,2,2,3,13,13,6,7,7,0,2,13,0,0,14,16,15,10,9,11,12,5,17,18] + list(range(11,19)) + [4,8]
    actual = {a[0]:a[2] for op,a in operations('init_religions') if op==501 and a[1]==254}
    assert actual == {sites['p_religious_site_%d'%i]:f for i,f in enumerate(expected,1)}

    slots, registers, shown = {}, {}, {}
    R = 1 << 56
    def run(name,*params):
        local = {}
        def read(v):
            if v >> 56 == 17:
                return local[v]
            if v >> 56 == 1:
                return registers[v]
            return v
        def write(dest,value):
            (registers if dest >> 56 == 1 else local)[dest] = value
        active, stack = True, []
        for op,a in operations(name):
            if op==4:
                stack.append([active,False])
            elif op==5:
                stack[-1][1] |= active
                active = stack[-1][0] and not stack[-1][1]
            elif op==3:
                active = stack.pop()[0]
            elif not active:
                continue
            elif op in (21,22):
                write(a[0],params[op-21])
            elif op==33:
                active = read(a[1]) <= read(a[0]) < read(a[2])
            elif op==31:
                active = read(a[0]) == read(a[1])
            elif op==0x8000001f:
                active = read(a[0]) != read(a[1])
            elif op==32:
                active = read(a[0]) > read(a[1])
            elif op==2133:
                write(a[0],read(a[1]))
            elif op==2120:
                write(a[0],read(a[1])+read(a[2]))
            elif op==2112:
                write(a[0],max(a[1],min(a[2]-1,read(a[0]))))
            elif op==520:
                write(a[0],slots.get((a[1],read(a[2])),0))
            elif op==500:
                slots[a[0],read(a[1])] = read(a[2])
            elif op==1:
                target = names[a[0]]
                if target != 'store_religion_name_s10':
                    run(target,*map(read,a[1:]))
            elif op==2320:
                shown[a[0]]=read(a[1])
            elif op==2060:
                shown["menu"]=a[0]
            elif op not in (1106,2321):
                raise AssertionError((name,op))
        assert not stack
        return registers.get(R)

    get = 'get_faith_relation'
    set_value = 'set_player_relation_with_faith'
    change = 'change_player_relation_with_faith'
    banners = set()
    for i in range(19):
        banners.add(run('faith_details',i))
        assert all(registers[R+j]>0 for j in range(5))
        assert run(get,i)==0
        run(set_value,i,i-6)
        run(change,i,3)
    assert len(banners)==12
    assert [run(get,i) for i in range(19)]==list(range(-3,16))
    run(change,0,-200)
    run(change,10,200)
    assert run(get,0)==-100 and run(get,10)==100
    saved = slots.copy()
    for bad in (-1,19,113):
        run(set_value,bad,17)
        run(change,bad,-4)
        assert run(get,bad)==0 and slots==saved
    print('PASS: %d factions, 36 holy sites, 19 faith lookups and independent standings, bounds and invalid IDs.'%count)

    # Compare against the original community-to-banner assignments in faith ID order.
    meshes = lines('meshes')[1:]
    for faith, number in enumerate([1,3,5,7,8,2,6,4,9,10,12,11,10,2,2,6,2,2,2]):
        assert meshes[run('faith_details',faith)].split()[0] == 'mesh_banner_religion%02d'%number
    tableaus = [row.split()[0] for row in lines('tableau_materials') if row.startswith('tab_')]
    for menu in ('menu_faith_report','menu_faith_list'):
        row = next(row for row in lines('menus') if row.startswith(menu+' '))
        tokens = iter(map(int,row.split()[4:]))
        ops = []
        for _ in range(next(tokens)):
            code,n = next(tokens),next(tokens)
            ops.append((code,[next(tokens) for _ in range(n)]))
        assert ops[0][0]==1 and names[ops[0][1][0]]=='faith_details'
        assert ops[1][0]==2133 and ops[1][1][1]==R
        assert ops[6]==(2032,[tableaus.index('tab_faith_banner'),ops[1][1][0],0])
    print('PASS: original banner mapping and both camp report menus.')

    troops=[l.split() for l in lines('troops') if l.startswith('trp_')]
    assert all(0<=int(t[7])<count for t in troops)
    records={i for i,t in enumerate(troops) if t[0].startswith('trp_culture_')}
    assert len(records)==28 and records==set(range(min(records),min(records)+28))
    native={a[0]:a[2] for op,a in operations("init_native_cultures") if op==500 and a[1]==1402}
    assert len(native)==331 and set(native.values())<=records
    roster={(a[0],a[1]):a[2] for fn in ('game_start','457_init_civilians') for op,a in operations(fn) if op==500 and a[0] in records}
    fields = set(range(1041,1046)) | set(range(1053,1059))
    assert set(roster)=={(i,j) for i in records for j in fields}
    print("PASS: 28 culture records, 331 troop assignments and 308 roster fields.")
    p = lines('presentations')
    tokens = iter(map(int,p[next(i for i,row in enumerate(p) if row.startswith('prsnt_barracks '))+1].split()[1:]))
    ops = []
    for _ in range(next(tokens)):
        code,n = next(tokens),next(tokens)
        ops.append((code,[next(tokens) for _ in range(n)]))
    gaps = [i for i,op in enumerate(ops) if op==(1,[names.index('prsnt_vc_menu_helper_gap')])]
    assert len(gaps)==3
    helper = list(operations('prsnt_vc_menu_helper_gap'))
    assert helper[1][0]==2105 and helper[1][1][-1]==15
    assert helper[11][0]==2106 and helper[11][1][-1]==45
    for i in gaps[:2]:
        heading = ops[i-3][1][0]
        assert ops[i-3]==(727,[heading,1])
        for offset, delta in ((-2,15),(1,30)):
            dest = ops[i+offset][1][0]
            assert ops[i+offset]==(2121,[dest,heading,delta])
            assert ops[i+offset+1]==(730,[1,dest])
    print("PASS: both barracks separators lowered 15 units, first rows unchanged.")

    # The shared banner does not pool player standings or clergy.
    ids={row[0]:i for i,row in enumerate(troops)}
    start=list(operations('game_start'))
    slavic=next(i for i,(op,a) in enumerate(start) if op==502 and a[1:]==[13,18])
    realm=start[slavic][1][0]
    assert start[slavic-2:slavic+4]==[
        (0x4000001f,[realm,40]),(31,[realm,41]),(502,[realm,13,18]),
        (5,[]),(31,[realm,42]),(502,[realm,13,17])]
    native_faith={a[0]:a[2] for op,a in operations('init_native_cultures') if op==500 and a[1]==15}
    for key,faith in [('21',17),('minor_6',17),('20',18)]:
        group=[unit for unit,c in native.items() if c==ids['trp_culture_'+key]]
        assert group and all(native_faith[u]==faith for u in group)
    clergy={a[0]:a[2] for op,a in operations('init_religions') if op==500 and a[1]==15}
    for key,faith in [('finno_ugric',17),('slavic',18)]:
        assert run('faith_details',faith)==run('faith_details',5)
        run('faith_details',faith)
        guide=ids['trp_'+key+'_paganism_guide']
        assert registers[R+4]==guide and clergy[guide]==clergy[ids['trp_'+key+'_elder']]==faith
    before=[run(get,i) for i in (5,17,18)]
    run(change,17,7)
    assert [run(get,i) for i in (5,17,18)]==[before[0],before[1]+7,before[2]]
    print("PASS: realm defaults, native troops, priests, shared pagan banner and separate standings.")

    # Verify the ten generic sites against the actual exported scenes, party
    # and troop slots, visitor order and dialogue conditions.
    scene_ids=[line.split()[0] for line in lines("scenes") if line.startswith("scn_")]
    scene_names=["mamre","mamre","german_temple_1","celtic_stone_circle",
                 "siwa","steppe_shrine","pagan_grove","pagan_grove","christian_monastery","fire_temple"]
    init=list(operations("init_religions"))
    site_fields={(a[0],a[1]):a[2] for op,a in init if op==501}
    people={(a[0],a[1]):a[2] for op,a in init if op==500}
    dialogue=lines("conversation")[2:]
    for n,scene in enumerate(scene_names,27):
        site=sites["p_religious_site_%d"%n]
        faith=expected[n-1]
        assert scene_ids[site_fields[site,10]]=="scn_"+scene
        first=ids["trp_site_27_keeper"]+3*(site-sites["p_religious_site_27"])
        for j,role in enumerate(("keeper","pilgrim","pilgrim_woman")):
            person=ids["trp_site_%d_%s"%(n,role)]
            assert people[person,15]==faith and people[person,44]==site_fields[site,19]
            assert bool(int(troops[person][4]) & 16)==(j==0)
            assert first+j==person
            if j==0:
                assert site_fields[site,7]==person and (1612,[site,person]) in init
            target="community_talk" if j==0 else "pilgrim_visit"
            assert any(row.startswith("dlga_start:"+target) and
                       row.split()[4:6]==["31","2"] and row.split()[7]==str(site) and
                       row.split()[11:13]==["31","2"] and row.split()[14]==str(person)
                       for row in dialogue if len(row.split())>=15)
        teaching="religion_explain_27_donatist" if faith==4 else "guide_teaching_%d"%faith
        assert any(row.startswith("dlga_"+teaching+":regular_member_talk") for row in dialogue)
        assert any(row.startswith("dlga_regular_member_talk:"+teaching+" ") for row in dialogue)
    print("PASS: 10 generic sites, existing scene IDs, keepers, 20 pilgrim types and guide dialogue.")

    # Match the compiled biography branches to the selector's actual global
    # and string IDs. The diplomacy and ruler descriptions are adjacent to
    # the original eleven biographies in the string table.
    bio = list(operations("mcc_get_character_background_text"))
    faith_var = (2 << 56) + lines("variables").index("background_answer_4")
    strings = [row.split()[0] for row in lines("strings")[2:]]
    keys = ("chalcedonian arianism coptic nestorian donatist paganism roman_paganism "
            "zoroastrianism zurvanism judaism semitic_paganism manichaeism samaritanism "
            "germanic_paganism celtic_paganism egyptian_paganism steppe_paganism "
            "finno_ugric_paganism slavic_paganism").split()
    for faith, key in enumerate(keys):
        branch = bio.index((31, [faith_var, faith]))
        expected_id = (3 << 56) + strings.index("str_background_religion_" + key)
        assert bio[branch+1] == (2320, [2, expected_id]), key
    print("PASS: all 19 character creation religion biographies.")

    # Playable origins. Check the exported branches, including the last entry.
    origin_var = (2 << 56) + lines("variables").index("background_answer_5")
    randomize = list(operations("mcc_random_settings"))
    benefit = list(operations("mcc_generate_skill_set"))
    location = list(operations("457_select_starting_center"))
    origin_bio = list(operations("store_origin_biography"))
    face = list(operations("set_player_face_according_culture"))
    assert (2136,[origin_var,min(records),max(records)+1]) in randomize
    assert (1,[names.index("store_origin_biography"),origin_var]) in bio
    def load_ops(presentation):
        source=lines('presentations')
        index=next(i for i,s in enumerate(source) if s.startswith('prsnt_'+presentation+' '))
        seq=iter(map(int,source[index+1].split()[1:]))
        for _ in range(next(seq)):
            op,n=next(seq),next(seq)
            yield op,[next(seq) for _ in range(n)]
    assert any(op==6 and a[1:]==[min(records),max(records)+1] for op,a in load_ops('mcc_character_creation'))
    assert any(op==6 and a[1:]==[0,19] for op,a in load_ops("mcc_character_creation"))
    assert any(op==1 and a[0]==names.index("store_origin_biography") for op,a in load_ops('select_lord'))
    keys=("gothic eastgermanic romanobriton northgermanic pictish sassanid roman "
          "westerngermanic caucasian romanmauri hunnic nubian caucasian_alan armenian "
          "jew irish slavic finnic coptic arabic hispano_roman frisian baltic mordvin "
          "scandzae tetraxitae_gothic western_alan iazyg").split()
    presets=keys[:20]+"roman northgermanic slavic finnic northgermanic gothic caucasian_alan caucasian_alan".split()
    presets[14]="jewish"
    assert len(keys)==len(records)==len(presets)
    place_ids={int(a[2]):a[3] for a in map(str.split,lines('parties')) if len(a)>10 and a[3].startswith('p_')}
    for j,culture in enumerate(sorted(records)):
        branch=(31,[origin_var,culture])
        assert branch in benefit
        i=origin_bio.index((31,[origin_bio[0][1][0],culture]))
        assert origin_bio[i+1]==(2320,[10,(3<<56)+strings.index("str_culture_"+keys[j])])
        k=face.index((31,[face[0][1][0],culture]))
        for offset,suffix in [(3,"_female"),(5,"")]:
            assert face[k+offset]==(2320,[0,(3<<56)+strings.index("str_face_culture_"+presets[j]+suffix)])
        if j>=20:
            i=benefit.index(branch)
            assert [a[1] for op,a in benefit[i+1:i+7] if op==2105]==[15,10,5,1,1,1]
            assert randomize[randomize.index(branch)+1]==(2133,[faith_var,[0,13,5,17,13,1,5,16][j-20]])
            i=location.index(branch)
            assert [op for op,a in location[i+1:i+4]]==[0x4000001f,31,2105]
            centers={place_ids[a[1]] for op,a in location[i+1:i+3]}
            assert len(centers)==2 and all(t.startswith(('p_castle_','p_town_')) for t in centers)
            assert all(0<roster[culture,t]<len(troops) for t in range(1041,1046))
    print("PASS: 28 playable cultures, biography and face mappings, 8 regional starts and bonuses.")

    # Parse nested Warband substitutions. Ignore the first field (the ID),
    # which can contain a shortened copy of a quick string.
    import re
    def verify_placeholders(text, source):
        stack = []
        for pos, char in enumerate(text):
            if char == "{":
                stack.append(pos)
            elif char == "}":
                if not stack:
                    raise ValueError("Unexpected closing brace in " + source)
                tag = text[stack.pop()+1:pos]
                if not re.match(r"^(?:!|playername|s[0-9]+|reg[0-9]+|reg[0-9]+\?[^:]*:.*|[^/{}]+/[^/{}]+)$", tag):
                    raise ValueError("Bad placeholder in %s {%s}" % (source, tag))
        if stack:
            raise ValueError("Unclosed placeholder in " + source)
    for table in ("strings", "quick_strings", "menus", "conversation", "quests", "info_pages"):
        for number, row in enumerate(lines(table), 1):
            ident, _, text = row.partition(" ")
            verify_placeholders(text, "%s.txt line %d (%s)" % (table,number,ident))
    for malformed in ("(reg4?She:He}", "{reg?her:his}", "{reg15?{reg16}:{reg17?text:}"):
        try:
            verify_placeholders(malformed, "negative test")
        except ValueError:
            continue
        raise AssertionError("Invalid placeholder accepted")
    print("PASS: placeholder syntax across six exported text tables.")

    # Confirm that the compiled relation worker indexes from 1451 and the
    # native-culture reader and initializer agree on 1402.
    rel_ops = list(operations("troop_change_relation_with_troop"))
    assert sum(op==2120 and a[-1]==1451 for op,a in rel_ops)==2
    assert any(op==520 and a[-1]==1402 for op,a in operations("get_page_no_of_troop_tree_for_troop_on"))
    assert all(1402 != 1451 + i for i in range(len(troops)))
    print("PASS: native culture is outside the troop relationship range.")


    # Exercise each compiled text selector and verify the actual menu targets.
    quick=lines("quick_strings")[1:]
    def quick_text(value):
        assert value>>56 == 22
        return quick[value % R].partition(" ")[2].replace("_"," ")
    menu_ids=[r.split()[0] for r in lines("menus") if r.startswith("menu_")]
    building_names=["Manichaean House of Prayer","Samaritan Synagogue","Sacred Germanic Grove",
                    "Celtic Sanctuary","Egyptian Temple","Steppe Ritual Sanctuary",
                    "Sacred Forest Grove","Slavic Sacred Grove"]
    services=set()
    for faith,building in enumerate(building_names,11):
        shown.clear()
        run("local_worship_building",faith)
        assert quick_text(shown[0])==building and "{s10}" in quick_text(shown[1])
        shown.clear()
        run("local_rites",faith)
        services.add(quick_text(shown[59]))
        if faith>=13:
            assert registers[R]==[1,2,2,3,4,5][faith-13]
            assert quick_text(shown[48]) and quick_text(shown[47])
        else:
            assert 48 not in shown
        run("local_rest_event",faith)
        assert menu_ids[shown["menu"]]=="menu_457_rest_faith_%d"%faith
        run("faith_details",faith)
        for reg,role in ((1,"pilgrim"),(2,"pilgrim_woman")):
            person=registers[R+reg]
            assert person==ids["trp_site_%d_%s"%(faith+16,role)] and clergy[person]==faith
        assert clergy[registers[R+4]]==faith
        for topic in ("memory","counsel","festival"):
            state="local_%s_%d"%(topic,faith)
            assert any(r.startswith("dlga_community_talk:"+state+" ") for r in dialogue)
            assert any(r.startswith("dlga_"+state+":community_talk ") for r in dialogue)
        assert any(r.startswith("dlga_guide_local_counsel_%d:regular_member_talk"%faith) for r in dialogue)
        assert any(r.startswith("dlga_community_join:community_talk") and r.split()[7]==str(faith)
                   for r in dialogue if r.split()[3:6]==["1","31","2"])
    assert len(services)==8
    assert all(clergy[site_fields[p,7]]==f for p,f in actual.items())
    assert sum(13<=f<=18 for f in actual.values())==14
    assert "mno_paganism_dedication_local " in " ".join(lines("menus"))
    print("PASS: 8 buildings, services, welcomes, guide and keeper conversations, rest events and 14 dedication sites.")

    assert set(native)<=set(native_faith)
    for fn in ("game_start","init_religions","init_minor_factions","457_init_outlaw_identities"):
        for op,a in operations(fn):
            if op==500 and a[1]==15 and a[0] in native:
                # A mixed group of federates deliberately has no single faith.
                desired=-1 if a[0]==ids["trp_miles_foederatus_germani"] else native_faith[a[0]]
                assert a[2]==desired,(fn,troops[a[0]][0])
    def troop_faith(fn):
        return {a[0]:a[2] for op,a in operations(fn) if op==500 and a[1]==15}
    for fn,groups in [
        ("initialize_npcs", [(17,"npc27"),(16,"npc5 npc25"),(13,"npc7 npc10 npc17")]),
        ("init_minor_factions", [(16,"valentia_king aurelianorum_king iazyg_king"),(13,"heruli_king"),(0,"gallic_saxon_king")]),
        ("457_init_outlaw_identities", [(13,"taiga_bandit heruli_slave heruli_warrior heruli_horseman"),(12,"samaritan_rebel samaritan_zealot"),(16,"unique_bandit_2 black_khergit_horseman")])]:
        values=troop_faith(fn)
        for faith,group in groups:
            assert all(values[ids["trp_"+unit]]==faith for unit in group.split())
    assert all(0<=v<19 for v in native_faith.values())
    for record,faith in zip(sorted(records),[1,13,0,13,14,7,0,13,0,4,16,15,16,2,9,14,18,17,2,10,0,13,5,17,13,1,16,16]):
        for field in range(1041,1046):
            assert roster[record,field] in native_faith
        for field in range(1053,1057):
            assert native_faith[roster[record,field]]==faith
    centers={row[3]:int(row[2]) for row in map(str.split,lines("parties"))
             if len(row)>8 and row[3].startswith(("p_town_","p_castle_","p_village_"))}
    local={a[0]:a[2] for op,a in start if op==501 and a[1]==254}
    for faith,places in [(13,"castle_109 castle_110 village_291"),(15,"town_42 castle_135 village_256 village_345"),
                         (16,"castle_139 village_349"),(17,"castle_115 town_48"),(18,"town_47 village_283"),
                         (2,"town_55 village_331"),(9,"village_347 village_348")]:
        for place in places.split():
            assert local[centers["p_"+place]]==faith,place
    print("PASS: native defaults, recruitment and civilian coverage, local settlement overrides and all 36 keepers.")


    # Existing culture and string IDs are deliberately stable across the rename.
    israelite=ids["trp_culture_18"]
    assert troops[israelite][1:3]==["Israelite","Israelite"]
    assert any(r.startswith("str_culture_jew You_are_an_Israelite.") for r in lines("strings"))
    for unit in ("levy","slinger","footman","civilian","peasant_woman","civilian_walker","peasant_woman_walker"):
        assert troops[ids["trp_jewish_"+unit]][1].startswith("Israelite_")
    for place in ("town_22","village_347","village_348"):
        assert (501,[centers["p_"+place],19,israelite]) in start
    for number,faith in [(21,9),(23,12),(28,12)]:
        site=sites["p_religious_site_%d"%number]
        assert site_fields[site,19]==israelite and actual[site]==faith
    for fn,faith,units in [
        ("initialize_npcs",9,"npc1"),
        ("init_religions",9,"jewish_rabbi mamre_rabbi mamre_pilgrim mamre_pilgrim_woman"),
        ("init_religions",12,"samaritan_elder samaritanism_guide site_28_keeper site_28_pilgrim site_28_pilgrim_woman"),
        ("init_bandit_factions",12,"jewish_agitator"),
        ("457_init_outlaw_identities",12,"samaritan_rebel samaritan_zealot")]:
        attrs={(a[0],a[1]):a[2] for op,a in operations(fn) if op==500}
        for unit in units.split():
            u=ids["trp_"+unit]
            assert attrs[u,44]==israelite and attrs[u,15]==faith,unit
    i=randomize.index((31,[origin_var,israelite]))
    roll=randomize[i+1][1][0]
    assert randomize[i+1:i+8]==[(2136,[roll,0,2]),(4,[]),(31,[roll,0]),
        (2133,[faith_var,9]),(5,[]),(2133,[faith_var,12]),(3,[])]
    assert list(operations("cf_457_jewish_lordship_eligible"))[:3]==[
        (540,[0,44,israelite]),(0x40000000|540,[0,15,12]),(540,[0,15,9])]
    print("PASS: shared Israelite culture, separate Jewish and Samaritan identities, locations and random origins.")

    # The basilica is reached from Carthago, independent of the map site range.
    menus=lines("menus")
    def options(key):
        return menus[next(i for i,row in enumerate(menus) if row.startswith("menu_"+key+" "))+1]
    town=options("town")
    order=re.findall(r"\bmno_(\w+) ",town)
    assert order[order.index("town_leave")-1]=="visit_basilica_restituta"
    assert sum(r.count("mno_visit_basilica_restituta ") for r in menus)==1
    carthago=centers["p_town_17"]
    current=(2<<56)+lines("variables").index("current_town")
    entry=town.split("mno_visit_basilica_restituta ")[1].split("mno_town_leave")[0].split()
    assert entry[1:5]==["31","2",str(current),str(carthago)]
    assert entry[-4:]==["2060","1",str(menu_ids.index("menu_basilica_restituta")),"."]
    church=options("basilica_restituta")
    assert re.findall(r"\bmno_(\w+) ",church)==["enter_basilica","religious_center_2","religious_center_3","religious_center_4","basilica_return"]
    hall=scene_ids.index("scn_castle_40_interior")
    missions=[r.split()[0] for r in lines("mission_templates") if r.startswith("mst_")]
    assert "1911 1 %d "%missions.index("mst_basilica_restituta") in church
    assert "1910 1 %d "%hall in church and "1261 1 %d "%hall in church
    for i,unit in enumerate(("arian_priest","gothic_civilian_walker","gothic_peasant_woman_walker"),16):
        actor=ids["trp_"+unit]
        assert "1263 2 %d %d "%(i,actor) in church
        assert any(r.startswith("dlga_start:") and r.split()[1]==str(actor)
                   and r.split()[6:8]==[str(current),str(carthago)] and r.split()[14]==str(hall)
                   for r in dialogue)
    assert "2060 1 %d "%menu_ids.index("menu_town") in church
    print("PASS: Carthago-only basilica option before Leave, shared hall, priest, congregation and return link.")

    # Each village has one elder in the same order as the village parties.
    villages={k:v for k,v in centers.items() if k.startswith("p_village_") and k[10:].isdigit()}
    assert len(villages)==342
    first=villages["p_village_1"]
    stop=max(villages.values())+1
    assert set(villages.values())==set(range(first,stop))
    assert ids["trp_merchants_end"]-ids["trp_village_1_elder"]==len(villages)
    for key,v in villages.items():
        elder=ids["trp_village_1_elder"]+v-first
        assert elder==ids["tr"+key+"_elder"]<ids["trp_merchants_end"]
        assert int(troops[elder][4]) & 16
    fields={(a[0],a[1]):a[2] for op,a in start if op==501}
    owners={a[1]:a[2] for op,a in start if op==1 and a[0]==names.index("give_center_to_faction_aux")}
    grants={a[1]:a[2] for op,a in start if op==1 and a[0]==names.index("give_center_to_lord")}
    economy=list(operations("initialize_economic_information"))
    for number,bound,culture,faith,exterior,owner in (
            (353,"town_22",18,12,"roman_2",9),(354,"town_19",6,11,"eastern_1",13),
            (355,"castle_43",6,8,"eastern_2",13)):
        v=villages["p_village_%d"%number]
        assert fields[v,120]==centers["p_"+bound] and fields[v,254]==faith
        assert fields[v,19]==ids["trp_culture_%d"%culture]
        assert scene_ids[fields[v,10]]=="scn_village_"+exterior
        assert fields[v,50]>0 and owners[v]==owner and v in grants
        assert len({a[1] for op,a in economy if op==501 and a[0]==v})==8
    # Ctesiphon and the Celtic realm inherit their faith through the realm loop.
    covered={f for v,f in local.items() if centers["p_town_1"]<=v<stop}
    for town,owner,faith in (("p_town_19",13,7),("p_town_2",12,14)):
        assert owners[centers[town]]==owner and centers[town] not in local
        assert any(op in (31,0x4000001f) and a==[realm,owner]
                   and (502,[realm,13,faith]) in start[i+1:i+3] for i,(op,a) in enumerate(start))
        covered.add(faith)
    assert covered==set(range(19))
    assert set(actual.values())|{1}==covered
    print("PASS: 342 elder offsets, three new village economies, bindings and scenes, settlement and worship coverage.")

    assignments=troop_faith("game_start")
    assignments.update(clergy)
    guides=set()
    for faith in range(19):
        run("faith_details",faith)
        guide=registers[R+4]
        assert guide == ids["trp_roman_priest"] + faith
        assert assignments[guide]==faith and not int(troops[guide][4]) & 16
        guides.add(guide)
    assert len(guides)==19
    for faith in (4,8):
        assert any(r.startswith("dlga_community_teach:community_talk") and r.split()[7]==str(faith) for r in dialogue)
        assert any(r.startswith("dlga_pilgrim_story:close_window") and r.split()[8]==str(faith) for r in dialogue)
        for topic in ("memory","counsel","festival"):
            assert any(r.startswith("dlga_local_%s_%d:community_talk"%(topic,faith)) for r in dialogue)
    finish=list(operations("cf_check_building_finished"))
    i=next(i for i,(op,a) in enumerate(finish) if op==501 and a[1]==254)
    place,slot,god=finish[i][1]
    assert finish[i-3:i]==[(521,[god,place,161]),(4,[]),(33,[god,0,19])]
    elder=finish[i+3][1][0]
    assert finish[i+2:i+6]==[(33,[place,first,stop]),(521,[elder,place,25]),
        (33,[elder,ids["trp_village_1_elder"],ids["trp_merchants_end"]]),(500,[elder,15,god])]
    print("PASS: 19 distinct clergy, Donatist and Zurvanite conversations, temple completion and elder faith updates.")

    # Compare every exported position to the IDs used when compiling numeric references.
    root=Path(__file__).resolve().parent
    parties=[row.split() for row in lines("parties")[2::2]]
    for table,rows,col in (("troops",troops,0),("parties",parties,3)):
        entries=[line.split() for line in (root/("ID_"+table+".py")).read_text().splitlines()
                 if line.strip() and not line.startswith("#")]
        assert len(entries)==len(rows)==len(set(row[col].lower() for row in rows)),table
        for i,(entry,row) in enumerate(zip(entries,rows)):
            assert entry==[row[col].lower(),"=",str(i)],(table,i,entry,row[col])
    for i,row in enumerate(troops):
        assert int(row[5])%65536<len(scene_ids) and 0<=int(row[7])<count,row[0]
        for target in map(int,row[8:10]):
            assert target==0 or (0<target<len(troops) and target!=i),row[0]
    for i,row in enumerate(parties):
        assert int(row[1])==int(row[2])==i and 0<=int(row[8])<count,row[3]
        assert len(row)==22+4*int(row[21]),row[3]
        assert all(0<=int(u)<len(troops) for u in row[22::4]),row[3]
    print("PASS: %d troop and %d party IDs, upgrade targets, scene references and starting stacks."%(len(troops),len(parties)))

    towns=["p_town_%d"%n for n in range(1,57)]
    castles=["p_castle_%d"%n for n in range(1,152) if n!=108]
    skipped={8,74,76,87,97,124,221,252,274,281,324,326,328}
    village_keys=["p_village_%d"%n for n in range(1,356) if n not in skipped]
    assert [r[3] for r in parties[centers["p_town_1"]:stop]]==towns+castles+village_keys
    assert parties[stop][3]=="p_salt_mine"
    site_first=sites["p_religious_site_1"]
    assert [r[3] for r in parties[site_first:site_first+37]]==[
        "p_religious_site_%d"%n for n in range(1,37)]+["p_religious_sites_end"]
    for i,key in enumerate(towns+castles):
        assert ids["tr"+key+"_seneschal"]==ids["trp_town_1_seneschal"]+i+(centers[key]>=centers["p_castle_109"])
        assert 0<owners[centers[key]]<count,key
    for i,key in enumerate(towns):
        for role in "arena_master armorer weaponsmith tavernkeeper merchant horse_merchant mayor master_craftsman".split():
            unit=ids["tr"+key+"_"+role]
            assert unit==ids["trp_town_1_"+role]+i,(key,role)
            location={"arena_master":"arena","tavernkeeper":"tavern","merchant":"store"}.get(role)
            if location:
                assert scene_ids[int(troops[unit][5])%65536]=="scn"+key[1:]+"_"+location,(key,role)
        for role in "center castle prison walls tavern store arena alley".split():
            assert scene_ids[scene_ids.index("scn_town_1_"+role)+i]=="scn"+key[1:]+"_"+role,(key,role)
    for slot,role in [(10,"exterior"),(11,"interior"),(12,"prison")]:
        assert any(op==501 and args[0]>=2**56 and args[1:]==[slot,scene_ids.index("scn_castle_34_"+role)]
                   for op,args in start),role
    for v in villages.values():
        fixed={a[2] for op,a in start if op==501 and a[:2]==[v,120]}
        assert len(fixed)<=1 and all(centers["p_town_1"]<=p<first for p in fixed),v
    print("PASS: 56 town staff and scene sets, 206 court chests, 150 castle positions, 342 village positions and 36 holy sites.")

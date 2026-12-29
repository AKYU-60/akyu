import el
P2=[(.5,[('kiw',"Salut Fraisio. Tu viens à mon mariage ?",.1)],.8),
(.4,[('nar',"Le lendemain, tout le monde est à la mairie.",.25),('mai',"Fraisa, veux-tu épouser Kiwano ?",.1)],.4),
(.55,[('fio',"Arrêtez tout !",.1)],.5),
(.35,[('mam',"Fraisio, écoute-moi. Kiwano est ton frère !",.1)],.9),
(.3,[('nar',"Le vieux kiwi avait deux fils.",.1)],.7),
(.4,[('kiw',"Je le savais. Je voulais juste l'héritage !",.1)],.6),
(.35,[('fra',"Menteur ! C'est fini !",.1)],1.7),
(.4,[('kid',"Papa ? Tu rentres à la maison ?",.1)],.5),
(.3,[('fio',"Pardonne-moi, Fraisa.",.35),('fra',"Viens là, gros bêta.",.1)],1.5),
(.4,[('nar',"Neuf mois plus tard, un deuxième bébé arrive.",.1)],.5),
(.8,[('fio',"Pourquoi il est jaune ?!",.1)],.7),
(.4,[('nar',"Et devinez qui est jaune, lui aussi ?",.1)],3.6)]
P3=[(.3,[('nar',"Un vieil avocat pauvre entre dans un restaurant de luxe.",.1)],.4),
(.35,[('cit',"Dehors ! On ne sert pas les clochards ici !",.1)],.5),
(.35,[('nar',"Seule Clémentine, la serveuse, a pitié de lui.",.2),('cle',"Tenez, monsieur. C'est mon repas.",.1)],.5),
(.4,[('cit',"Clémentine ! Tu es virée !",.1)],.7),
(.4,[('nar',"Elle rentre chez elle en pleurant, sans un sou.",.1)],.9),
(.4,[('nar',"Mais le lendemain, une limousine s'arrête devant sa porte.",.1)],1.0),
(.5,[('avo',"Bonjour Clémentine. Ce restaurant est à moi.",.3),('avo',"Et maintenant, il est à toi !",.1)],.8),
(.4,[('cit',"Bienvenue, madame la patronne.",.35),('cle',"Citrono... Tu es viré !",.1)],1.1),
(.4,[('nar',"Mais l'avocat cache encore un secret.",.1)],.5),
(.4,[('avo',"Clémentine... Je suis ton père.",.1)],3.6)]
el.TAG.update({"Salut Fraisio":"[smug]","Le lendemain, tout":"[storytelling]","Fraisa, veux":"[solemn]","Arrêtez":"[shouting]","Fraisio, écoute":"[elderly woman, desperate]","Le vieux kiwi":"[mysterious]","Je le savais":"[evil laugh]","Menteur":"[furious]","Papa ?":"[little child, hopeful]","Pardonne":"[crying]","Viens là":"[tender]","Neuf mois":"[storytelling]","Pourquoi il est jaune":"[shocked, shouting]","Et devinez qui est jaune":"[curious]",
"Un vieil":"[storytelling]","Dehors":"[furious, shouting]","Seule":"[tender]","Tenez":"[gentle]","Clémentine !":"[furious, shouting]","Elle rentre":"[sad]","Mais le lendemain":"[excited]","Bonjour Clém":"[warm]","Et maintenant":"[joyful]","Bienvenue":"[nervous]","Citrono":"[proud]","Mais l'avocat":"[mysterious]","Clémentine...":"[emotional]"})
el.TAG=dict(sorted(el.TAG.items(),key=lambda k:-len(k[0])))

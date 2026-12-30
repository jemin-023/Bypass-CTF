from lib import *
import networkx as nx
J=note(19)['evidence'][0]['json'];G=nx.MultiDiGraph() if False else nx.DiGraph();ed={}
for i,a,b,c,w in J['edges']:assert (a,b) not in ed;ed[a,b]=i;G.add_edge(a,b,capacity=c,weight=w)
G.add_node(0,demand=-J['demand']);G.add_node(J['nodes']-1,demand=J['demand'])
w,f=nx.network_simplex(G)
ans(19,f'{w}|'+','.join(sorted(f'{ed[a,b]}:{x}' for a in f for b,x in f[a].items() if x)))

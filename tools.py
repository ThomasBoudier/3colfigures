import numpy as np
import random
import matplotlib.pyplot as plt
from matplotlib import colors   

def coloring(n, X=[1,3,2,1,2,1,2,1,3,1,2]):
    """gives a random coloring of a n by n grid with 3 colors"""
    if n%2 != 1:
        n += 1
    M = np.zeros((n, n), dtype=int)
    #first color the first line using repeatly the segment X
    t=0
    for i in range(n):
        M[0,i] = X[t]
        t = (t + 1) % len(X)
    #then save the current matrix
    M_prev = M.copy()
    #then two rows at the time, color by randomly selecting a node that has color 0 and make it pick the lowest available color
    #when no color is possible, revert to the previous matrix and start again
    for j in range(1, n,2):
        #M[j,:] = 0
        flag = False
        zero_positions = [(x,y) for x in range(n) for y in [j,j+1]]
        while flag==False:
            
            (x,y) = random.choice(zero_positions)
            avail_colors = available_color(M, y,x)
            zero_positions.remove((x,y))
            #print(zero_positions, avail_colors,flag)
            if len(avail_colors) == 0:
                M = M_prev.copy()
                M[j,:] = 0
                M[j+1,:] = 0
                zero_positions = [(x,y) for x in range(n) for y in [j,j+1]]    
            else:
                M[y,x] = min(avail_colors)
            if zero_positions==[]:
                M_prev = M.copy()
                flag = True

    return M[:n,:n]

def neighbors_list(x,y,n):
    """gives the list of neighbors of the cell (x,y) in a grid of size n by n"""
    N = []
    if x > 0:
        N.append((x-1,y))
    if x < n-1:
        N.append((x+1,y))  
    if y > 0:  
        N.append((x,y-1))
    if y < n-1: 
        N.append((x,y+1))
    return N

def available_color(M,x,y):
    """gives the list of available colors for the cell (x,y) in the grid M"""
    n = M.shape[0]
    N = neighbors_list(x,y,n)
    used_colors = set()
    for (i,j) in N:
        #print(i,j,x,y)
        if M[i,j] != 0:
            used_colors.add(M[i,j])
    all_colors = {1, 2, 3}
    return list(all_colors - used_colors) 

def print_2d(M):
    """print the matrix M using a grid format and matplotlib"""
    colormap = colors.ListedColormap(['white', 'yellowgreen', 'wheat','black'])
    plt.imshow(M, vmin=0.0, vmax=3.0, cmap = colormap, interpolation='nearest')
    plt.xticks([])
    plt.yticks([])
    plt.show()

def regions_function(M):
    """computes the 'regions' map of M aka recognize the natural borders between two different regions 1-2 and 2-1
    a change of region may happen when a 3 appears: X 3 X means no change of region
    X 3 Y means change of region. If X <Y then the altitude is +1 else -1"""

    A = np.zeros(M.shape, dtype=int)
    n = M.shape[0]

    #the left north corner is altitude 0
    A[0,0] = 0
    #then we identify the vertices that are definitly in the same region
    #aka the ones for which there is a path from the north west corner without crossing a 3
    #to do that: first go line by line; when there are no 3s between two vertices they are in the same region

    regions = [[(i,j)] for i in range(n) for j in range(n) if M[i,j]!=3] #list of regions, each region is a list of coordinates
    #print(regions)
    flag = False

    def routine(regions, flag):
        for i in range(len(regions)):
            for j in range(i):
                #print(regions, len(regions))
                r1 = regions[i]
                r2 = regions[j]
                if neighboring_regions(r1, r2):
                    regions = merge_regions(regions, r1, r2)
                    flag = True
                    return regions, flag
        return regions, flag
    
    
    
    def merge_regions(regions,r1, r2):
        """merges two regions avoiding duplicates and remove r1,r2 from regions"""
        new_region = list(set(r1) | set(r2))
        regions.remove(r1)
        regions.remove(r2)
        regions.append(new_region)
        return regions

    def neighboring_regions(r1, r2):
        """decide if there are nodes in r1 and r2 that are neighbors"""
        for (x1,y1) in r1:
            for (x2,y2) in r2:
                if (x2,y2) in neighbors_list(x1,y1,n):
                    return True
        return False
       


    flag = True
    while flag:
        flag = False
        regions, flag =routine(regions, flag)
    return regions

def altitude(M):
    """generates the altitude map. First create the regions from regions(.) then create altitude map from the regions"""
    regions = regions_function(M)

    #1st a function that gives to each region its altitude using the colors of M
    def region_altitude(region,M):
        #find a path from (0,0) to any node in region and compute the altitude along that path
        n = M.shape[0]
        target = min(region)  
        i,j= target
        path = [(0,x) for x in range(j+1)] + [(y,j) for y in range(1,i+1)]
        alt = 0
        for node in range(1,len(path)-1):
            a,b,c = M[path[node-1][0], path[node-1][1]], M[path[node][0], path[node][1]], M[path[node+1][0], path[node+1][1]]
            if b == 3 and a != c:
                if a < c:
                    alt += 1
                else:
                    alt -= 1
        return alt  
    
    region_altitudes = {}
    for region in regions:
        region_altitudes[tuple(region)] = region_altitude(region,M)
    
    #then build the altitude map A
    A = np.zeros(M.shape, dtype=int)
    for region in regions:
        alt = region_altitudes[tuple(region)]
        for (x,y) in region:
            A[x,y] = alt

    #also we dont forget to deal with the 3s: they take the altitude of the lowest neighbor
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if M[i,j] == 3:
                N = neighbors_list(i,j,M.shape[0])
                neighbor_alts = [A[x,y] for (x,y) in N]
                A[i,j] = min(neighbor_alts)

    #finally we want only positive numbers:
    A = A - np.min(A)
    

    return A
    
    #2nd use regions + altitudes to build the altitude map A

def print_3d(M):
    """print the content of M using a 3d plot with matplotlib. The altitude function is quite litterally the altitude mapping aka how high each cell is. The color of each cell is given by the values of M. The color map is the same as in print_2d"""

    altitude_map = altitude(M)
    altitude_map  = altitude_map/np.max(altitude_map)  #normalize to [0,1] for better visualization
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    n = M.shape[0]
    x = np.arange(0, n, 1)
    y = np.arange(0, n, 1)
    X, Y = np.meshgrid(x, y)
    colormap = colors.ListedColormap(['yellowgreen', 'wheat','black'])
    #the color of each cell is given by M[x,y]: nodes of M that are 1 are yellowgreen, 2 are wheat, 3 are black
    ax.plot_surface(X, Y, altitude_map, facecolors=colormap((M-1)/2), rstride=1, cstride=1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zlim(0, 10)
    #hide legend
    ax.set_axis_off()
    plt.show()





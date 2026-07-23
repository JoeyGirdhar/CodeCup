// CodeCup 0.1 greedy bot — single file C++20
// Compile: g++ -Wall -pipe -O2 -march=native -g --std=c++20 -lm -o z01
#include <bits/stdc++.h>
using namespace std;

// Board: row letters a..h (0..7), column numbers 1..8 (0..7)
static const int N = 8;
static const string RED_START = "WFNADAAADDFDAAAA";

struct Move {
  int fx=-1, fy=-1, tx=-1, ty=-1;
  char revivePiece=0;
  bool isRevive() const { return revivePiece!=0; }
  static string sq(int c,int r){ string s; s.push_back(char('a'+r)); s.push_back(char('1'+c)); return s; }
  string toString() const { if(isRevive()){ string s; s.push_back(revivePiece); s+=sq(tx,ty); return s; } return sq(fx,fy)+sq(tx,ty); }
  bool operator==(const Move& o) const { return fx==o.fx && fy==o.fy && tx==o.tx && ty==o.ty && revivePiece==o.revivePiece; }
};

struct Game {
  array<array<char,N>,N> B{}; // B[row][col]
  bool redToMove=true;
  multiset<char> capRed, capBlue; // Red holds lowercases captured from Blue; Blue holds uppercases captured from Red
  vector<Move> history;

  static bool inb(int c,int r){ return c>=0 && c<8 && r>=0 && r<8; }
  static bool isRed(char c){ return c>='A' && c<='Z'; }
  static bool isBlue(char c){ return c>='a' && c<='z'; }

  void clear(){
    for(auto& r:B) r.fill('.');
    capRed.clear(); capBlue.clear();
    redToMove=true; history.clear();
  }

  void applyStart(const string& redSeq, const string& blueSeqLower){
    clear();
    for(int col=0; col<8; ++col){ B[0][col] = redSeq[col]; }
    for(int col=0; col<8; ++col){ B[1][col] = redSeq[8+col]; }
    for(int col=0; col<8; ++col){ B[6][col] = (char)tolower(blueSeqLower[col]); }
    for(int col=0; col<8; ++col){ B[7][col] = (char)tolower(blueSeqLower[8+col]); }
  }

  static vector<pair<int,int>> deltasFor(char p){
    char t = isRed(p) ? p : (char)toupper(p);
    vector<pair<int,int>> D;
    auto ortho=[&](int k){ int s[2]={+1,-1}; for(int d:s){ D.emplace_back(d*k,0); D.emplace_back(0,d*k);} };
    auto diag=[&](int k){ int s[2]={+1,-1}; for(int sx:s) for(int sy:s) D.emplace_back(sx*k,sy*k); };
    if(t=='W')      ortho(1);
    else if(t=='F') diag(1);
    else if(t=='D') ortho(2);
    else if(t=='A') diag(2);
    else if(t=='N'){ int dx[8]={+1,+1,-1,-1,+2,+2,-2,-2}; int dy[8]={+2,-2,+2,-2,+1,-1,+1,-1}; for(int k=0;k<8;k++) D.emplace_back(dx[k],dy[k]); }
    sort(D.begin(),D.end());
    D.erase(unique(D.begin(),D.end()),D.end());
    return D;
  }

  vector<Move> genMoves() const {
    vector<Move> ms;
    for(int r=0;r<N;++r){
      for(int c=0;c<N;++c){
        char pc=B[r][c];
        if(pc=='.') continue;
        if(redToMove){
          if(!isRed(pc)) continue;
        } else {
          if(!isBlue(pc)) continue;
        }
        for(auto [dc,dr]:deltasFor(pc)){
          int nc=c+dc, nr=r+dr;
          if(!inb(nc,nr)) continue;
          char t=B[nr][nc];
          if(t=='.' || (isRed(pc)&&isBlue(t)) || (isBlue(pc)&&isRed(t))){
            Move m; m.fx=c; m.fy=r; m.tx=nc; m.ty=nr; ms.push_back(m);
          }
        }
      }
    }
    // Revives
    if(redToMove){
      for(char k: {'a','d','f','n','w'}){
        if(capRed.count(k)>0){
          for(int r=0;r<N;++r) for(int c=0;c<N;++c){
            if(B[r][c]=='.'){ Move m; m.tx=c; m.ty=r; m.revivePiece=(char)toupper(k); ms.push_back(m); }
          }
        }
      }
    } else {
      for(char k: {'A','D','F','N','W'}){
        if(capBlue.count(k)>0){
          for(int r=0;r<N;++r) for(int c=0;c<N;++c){
            if(B[r][c]=='.'){ Move m; m.tx=c; m.ty=r; m.revivePiece=(char)tolower(k); ms.push_back(m); }
          }
        }
      }
    }
    return ms;
  }

  bool wazirPresent(bool red) const {
    for(int r=0;r<N;++r) for(int c=0;c<N;++c){
      if(red && B[r][c]=='W') return true;
      if(!red && B[r][c]=='w') return true;
    }
    return false;
  }

  void apply(const Move& m){
    if(m.isRevive()){
      // Consume from captured pool
      if(redToMove){
        char need = (char)tolower(m.revivePiece);
        auto it = capRed.find(need);
        if(it!=capRed.end()) capRed.erase(it);
      } else {
        char need = (char)toupper(m.revivePiece);
        auto it = capBlue.find(need);
        if(it!=capBlue.end()) capBlue.erase(it);
      }
      B[m.ty][m.tx]=m.revivePiece;
      history.push_back(m);
      redToMove=!redToMove;
      return;
    }
    char c=B[m.fy][m.fx];
    char t=B[m.ty][m.tx];
    if(t!='.'){
      if(isRed(c)){
        capRed.insert((char)tolower(t)); // Red captured a blue piece
      } else {
        capBlue.insert((char)toupper(t)); // Blue captured a red piece
      }
    }
    B[m.fy][m.fx]='.';
    B[m.ty][m.tx]=c;
    history.push_back(m);
    redToMove=!redToMove;
  }
};

// Values
static inline int val(char p){
  switch((char)toupper(p)){
    case 'A': return 300;
    case 'D': return 350;
    case 'F': return 450;
    case 'N': return 700;
    case 'W': return 20000;
    default: return 0;
  }
}
static inline int centerBonus(int c,int r){
  static int cs[8]={0,1,2,3,3,2,1,0};
  return (cs[c]+cs[r])*3;
}

struct ScoredMove{ Move m; int score; };

static int evaluate(const Game& G){
  int score=0;
  for(int r=0;r<N;++r) for(int c=0;c<N;++c){
    char p=G.B[r][c]; if(p=='.') continue;
    int s=val(p);
    if(Game::isRed(p)) score += s + centerBonus(c,r);
    else score -= s + centerBonus(c,r);
  }
  auto ms = G.genMoves();
  int mob = (int)ms.size();
  score += (G.redToMove? +mob : -mob)/4;
  return score;
}

static bool isBackAndForth(const vector<Move>& hist, const Move& cand){
  if(hist.empty()) return false;
  const Move& last=hist.back();
  if(!cand.isRevive() && !last.isRevive()){
    return cand.fx==last.tx && cand.fy==last.ty && cand.tx==last.fx && cand.ty==last.fy;
  }
  return false;
}

static Move chooseMoveGreedy(const Game& Gin){
  auto moves = Gin.genMoves();
  vector<ScoredMove> pool;
  pool.reserve(moves.size());
  for(const auto& m: moves){
    int s=0;
    if(!m.isRevive()){
      char tgt = Gin.B[m.ty][m.tx];
      if(tgt=='w' || tgt=='W') s += 1000000;
      else if(tgt!='.') s += val(tgt) + 100;
    } else {
      s += val(m.revivePiece) + 50 + centerBonus(m.tx,m.ty);
    }
    pool.push_back({m,s});
  }
  sort(pool.begin(), pool.end(), [](const ScoredMove& a, const ScoredMove& b){ return a.score>b.score; });

  int bestScore = INT_MIN; Move best = pool.front().m;
  for(const auto& sm: pool){
    if(isBackAndForth(Gin.history, sm.m)) continue;
    Game G = Gin;
    G.apply(sm.m);
    int ev = evaluate(G);
    int total = ev + sm.score/10;
    if(total>bestScore){ bestScore=total; best=sm.m; }
  }
  return best;
}

static bool parseSq(const string& s,int& col,int& row){
  if(s.size()!=2) return false;
  row = s[0]-'a'; col = s[1]-'1';
  return col>=0 && col<8 && row>=0 && row<8;
}

int main(){
  ios::sync_with_stdio(false);
  cin.tie(nullptr);

  Game G;
  string line;
  bool amRed=false, amBlue=false, started=false;
  string myStart = RED_START;

  while(true){
    if(!getline(cin,line)) break;
    if(line=="Quit") break;

    if(line=="Start"){
      amRed=true; amBlue=false; started=true;
      cout<<myStart<<"\n"<<flush;
      if(!getline(cin,line)) break;
      if((int)line.size()!=16) line="aaaadddaaadaffnw";
      G.applyStart(myStart,line);
      Move m = chooseMoveGreedy(G);
      G.apply(m);
      cout<<m.toString()<<"\n"<<flush;
      continue;
    }

    if(!amRed && !amBlue && !started){
      amBlue=true; started=true;
      string redStart=line;
      if((int)redStart.size()!=16) redStart="WFNADAAADDFDAAAA";
      cout<<myStart<<"\n"<<flush;
      G.applyStart(redStart,myStart);
      if(!getline(cin,line)) break;
      if(line=="Quit") break;
      if(line.size()==4){
        int fx,fy,tx,ty;
        if(parseSq(line.substr(0,2),fx,fy) && parseSq(line.substr(2,2),tx,ty)){
          Move m; m.fx=fx;m.fy=fy;m.tx=tx;m.ty=ty; G.apply(m);
        }
      } else if(line.size()==3){
        int tx,ty;
        if(parseSq(line.substr(1,2),tx,ty)){
          Move m; m.revivePiece=line[0]; m.tx=tx; m.ty=ty; G.apply(m);
        }
      }
      Move m = chooseMoveGreedy(G);
      G.apply(m);
      cout<<m.toString()<<"\n"<<flush;
      continue;
    }

    if(line.empty()) continue;
    if(line.size()==4){
      int fx,fy,tx,ty;
      if(parseSq(line.substr(0,2),fx,fy) && parseSq(line.substr(2,2),tx,ty)){
        Move m; m.fx=fx;m.fy=fy;m.tx=tx;m.ty=ty; G.apply(m);
      } else continue;
    } else if(line.size()==3){
      int tx,ty;
      if(parseSq(line.substr(1,2),tx,ty)){
        Move m; m.revivePiece=line[0]; m.tx=tx; m.ty=ty; G.apply(m);
      } else continue;
    } else continue;

    Move m = chooseMoveGreedy(G);
    G.apply(m);
    cout<<m.toString()<<"\n"<<flush;
  }
  return 0;
}
